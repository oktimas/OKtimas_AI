# -*- coding: utf-8 -*-
"""Repo Clone Bridge — OKTIMAS ke andar clone hui upstream repos ka native darwaza.

Kya hai ye?
  Hassan ki 690-repo list (CAD/CNC/EDA/robotics/ocean/...) ke har repo ke liye
  ek hi engine: clone ka asli data padho, verify karo, search karo — agent ke
  tools se seedha. 690 baar boilerplate nahi, ek engine + thin specs.

Rules (non-negotiable)
  * READ-ONLY: ye module kahin bhi likhta nahi, kuch execute nahi karta.
  * No network, no LLM call, no secrets.
  * Jhoot nahi: repo present nahi -> {"ok": False, "present": False, "reason": ...}
  * Path guard: clone ke bahar koi path nahi (traversal block).
  * Budget: read <= 400 KB, grep <= 2500 files, tree <= 400 nodes.

Ops (dispatch(slug, op=...))
  info      — metadata + presence + license + entry points + languages
  status    — live files/git/path (jitna abhi disk par hai)
  scan      — languages, size, test dirs, head commit, license (cached)
  list      — directory listing (rel="")
  read      — ek text file (rel path, capped)
  grep      — regex search (pattern, ext filter, limit)
  tree      — chhota directory tree
"""
from __future__ import annotations

import json
import os
import re
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE_FILE = os.path.join(ROOT, "brain", "data", "cad690_state.json")
BUNDLE_FILE = os.path.join(ROOT, "brain", "data", "cad690_bundles.json")

MAX_READ_BYTES = 400 * 1024
MAX_GREP_FILES = 2500
MAX_GREP_HITS = 60
MAX_TREE_NODES = 400
TEXT_EXT = {".py", ".pyi", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".json",
            ".md", ".rst", ".txt", ".toml", ".cfg", ".ini", ".yml", ".yaml",
            ".c", ".h", ".cc", ".cpp", ".hpp", ".cxx", ".cs", ".java", ".kt",
            ".rs", ".go", ".rb", ".php", ".sh", ".ps1", ".bat", ".cmake",
            ".sql", ".lua", ".jl", ".r", ".m", ".f90", ".f", ".cu", ".xml",
            ".html", ".css", ".scss", ".svg", ".gitignore", ".env.example",
            ".dockerfile", ".mk", ".pyx", ".ipynb", ".qml", ".ui", ".vim",
            ".el", ".ex", ".exs", ".erl", ".hs", ".ml", ".scala", ".dart"}

_SCAN_CACHE: dict = {}


# --------------------------------------------------------------------- helpers
def _engine():
    """scripts/cad690_engine.py — single source of truth for list + homes."""
    try:
        from scripts import cad690_engine as eng  # noqa: WPS433
        return eng
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError("cad690 engine not importable: %s" % exc)


def homes() -> list:
    try:
        return list(_engine().HOMES)
    except RuntimeError:
        return [os.path.join(ROOT, "repos", "cad690"), os.path.join(ROOT, "repos"),
                r"D:\OKTIMAS_REPOS", r"F:\OKTIMAS_REPOS"]


def state_index() -> dict:
    """brain/data/cad690_state.json -> {slug: entry} (missing? empty dict)."""
    try:
        with open(STATE_FILE, encoding="utf-8") as fh:
            data = json.load(fh)
        return data.get("repos") or {}
    except (OSError, json.JSONDecodeError):
        return {}


def bundle_index() -> dict:
    """brain/data/cad690_bundles.json -> {slug: entry} (cloud git bundles)."""
    try:
        with open(BUNDLE_FILE, encoding="utf-8") as fh:
            return (json.load(fh).get("repos") or {})
    except (OSError, json.JSONDecodeError):
        return {}


def op_bundle(slug: str) -> dict:
    """Cloud bundle info — kaunsi repo ka portable git bundle kahan para hai."""
    entry = bundle_index().get(slug.lower())
    if not entry:
        return {"ok": True, "present": False, "slug": slug.lower(),
                "reason": "koi cloud bundle nahi (local clone ya bundle pass pending)"}
    present = bool(entry.get("bundle_path")) and os.path.exists(entry.get("bundle_path") or "")
    return {"ok": True, "present": present, "slug": slug.lower(),
            "status": entry.get("status"), "bundle_path": entry.get("bundle_path", ""),
            "size_mb": round((entry.get("size_bytes") or 0) / 2 ** 20, 2),
            "sha256": entry.get("sha256", ""),
            "restore_hint": "git clone <bundle_path> <dir>"}


def locate(slug: str) -> str:
    """Clone path (agar disk par hai), warna ''."""
    slug = (slug or "").strip().lower()
    if not slug or "/" in slug or slug.startswith("."):
        return ""
    for home in homes():
        path = os.path.join(home, slug)
        if os.path.isdir(path):
            return path
    return ""


def _guard(path_root: str, rel: str) -> str:
    """Clone ke andar hi rehna zaroori — traversal block."""
    rel = (rel or "").replace("\\", "/").strip().lstrip("/")
    if not rel:
        return path_root
    full = os.path.realpath(os.path.join(path_root, rel))
    root = os.path.realpath(path_root)
    if full != root and not full.startswith(root + os.sep):
        raise PermissionError("path escape blocked: %r" % rel)
    return full


def _is_text(path: str) -> bool:
    ext = os.path.splitext(path)[1].lower()
    if ext in TEXT_EXT:
        return True
    name = os.path.basename(path).lower()
    return name in ("license", "licence", "copying", "readme", "makefile",
                    "cmakelists.txt", "dockerfile")


def meta(slug: str) -> dict:
    """List row + verified state (number, name, url, license, status)."""
    entry = state_index().get(slug.lower())
    if entry:
        scan = entry.get("scan") or {}
        return {"n": entry.get("n"), "slug": entry.get("slug", slug.lower()),
                "name": entry.get("label") or entry.get("repo") or slug,
                "url": entry.get("url", ""),
                "license": (scan.get("license") or {}).get("spdx")
                           or entry.get("license_spdx") or "unknown",
                "status": entry.get("status", ""),
                "clone_path": entry.get("clone_path", ""),
                "entry_points": scan.get("entry_points") or [],
                "languages": scan.get("languages") or [],
                "build_hint": _build_hint(scan.get("entry_points") or [])}
    return {"n": None, "slug": slug.lower(), "name": slug, "url": "",
            "license": "unknown", "status": "", "clone_path": "",
            "entry_points": [], "languages": [], "build_hint": ""}


def _build_hint(entry_points: list) -> str:
    if "pyproject.toml" in entry_points or "setup.py" in entry_points:
        return "pip install -e . (python)"
    if "package.json" in entry_points:
        return "npm/pnpm install (node)"
    if "Cargo.toml" in entry_points:
        return "cargo build (rust)"
    if "go.mod" in entry_points:
        return "go build ./... (go)"
    if "CMakeLists.txt" in entry_points:
        return "cmake -B build && cmake --build build (c/c++)"
    if "Makefile" in entry_points:
        return "make"
    if "pom.xml" in entry_points or "build.gradle" in entry_points:
        return "maven/gradle build (java)"
    return ""


# --------------------------------------------------------------------- scanning
def scan(slug: str, rescan: bool = False) -> dict:
    """Repo facts (cached; cache key = path + mtime)."""
    path = locate(slug)
    if not path:
        return {"ok": False, "present": False,
                "reason": "not cloned yet (checked %s)" % ", ".join(homes())}
    key = slug.lower()
    try:
        mtime = os.path.getmtime(path)
    except OSError:
        mtime = 0
    cached = _SCAN_CACHE.get(key)
    if cached and not rescan and cached.get("mtime") == mtime:
        return cached["value"]
    try:
        facts = _engine().scan_repo(path)
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "present": True, "path": path,
                "reason": "scan failed: %s" % exc}
    value = {"ok": True, "present": True, "path": path, "slug": key}
    value.update(facts)
    value["build_hint"] = _build_hint(facts.get("entry_points") or [])
    _SCAN_CACHE[key] = {"mtime": mtime, "value": value}
    return value


# ------------------------------------------------------------------------- ops
def op_info(slug: str) -> dict:
    info = meta(slug)
    path = locate(slug)
    info["present"] = bool(path)
    info["clone_path"] = path or info.get("clone_path", "")
    if path and not info.get("entry_points"):
        found = scan(slug)
        if found.get("ok"):
            info["entry_points"] = found.get("entry_points") or []
            info["languages"] = found.get("languages") or []
            info["build_hint"] = found.get("build_hint", "")
            info["license"] = (found.get("license") or {}).get("spdx", "unknown")
    info["ok"] = True
    return info


def op_status(slug: str) -> dict:
    path = locate(slug)
    if not path:
        return {"ok": True, "present": False, "slug": slug.lower(),
                "reason": "not cloned", "checked_homes": homes()}
    files = 0
    for dirpath, dirnames, filenames in os.walk(path):
        dirnames[:] = [d for d in dirnames if d != ".git"]
        files += len(filenames)
        if files > 5000:
            break
    has_git = os.path.isdir(os.path.join(path, ".git"))
    return {"ok": True, "present": True, "slug": slug.lower(), "path": path,
            "has_git": has_git, "files": files,
            "refs_only": bool(has_git and files == 0),
            "checked_homes": homes()}


def op_list(slug: str, rel: str = "") -> dict:
    path = locate(slug)
    if not path:
        return {"ok": False, "present": False, "reason": "not cloned"}
    target = _guard(path, rel)
    if not os.path.isdir(target):
        return {"ok": False, "error": "not a directory: %r" % rel, "path": target}
    entries = []
    try:
        for name in sorted(os.listdir(target)):
            if name in (".git", "node_modules", "__pycache__", ".venv"):
                continue
            full = os.path.join(target, name)
            entries.append({"name": name,
                            "dir": os.path.isdir(full),
                            "size": os.path.getsize(full) if os.path.isfile(full) else 0})
    except OSError as exc:
        return {"ok": False, "error": str(exc)}
    return {"ok": True, "rel": rel, "count": len(entries), "entries": entries[:300]}


def op_read(slug: str, rel: str = "", max_bytes: int = 60_000) -> dict:
    path = locate(slug)
    if not path:
        return {"ok": False, "present": False, "reason": "not cloned"}
    target = _guard(path, rel)
    if not os.path.isfile(target):
        return {"ok": False, "error": "file not found: %r" % rel}
    cap = max(1024, min(int(max_bytes or 60_000), MAX_READ_BYTES))
    if not _is_text(target):
        return {"ok": False, "error": "not a text file (ext=%s)"
                % os.path.splitext(target)[1], "size": os.path.getsize(target)}
    try:
        with open(target, encoding="utf-8", errors="replace") as fh:
            text = fh.read(cap)
        return {"ok": True, "rel": rel, "bytes": len(text),
                "truncated": os.path.getsize(target) > cap, "text": text}
    except OSError as exc:
        return {"ok": False, "error": str(exc)}


def op_grep(slug: str, pattern: str = "", ext: str = "", limit: int = 20) -> dict:
    path = locate(slug)
    if not path:
        return {"ok": False, "present": False, "reason": "not cloned"}
    pattern = (pattern or "").strip()
    if not pattern:
        return {"ok": False, "error": "pattern required"}
    try:
        rx = re.compile(pattern)
    except re.error as exc:
        return {"ok": False, "error": "bad regex: %s" % exc}
    want = ("." + ext.strip().lstrip(".")) if ext else ""
    hits = []
    scanned = 0
    for dirpath, dirnames, filenames in os.walk(path):
        dirnames[:] = [d for d in dirnames
                       if d not in (".git", "node_modules", "__pycache__", ".venv",
                                    "dist", "build", "vendor")]
        for name in filenames:
            if scanned >= MAX_GREP_FILES or len(hits) >= MAX_GREP_HITS:
                break
            full = os.path.join(dirpath, name)
            if want and os.path.splitext(name)[1].lower() != want:
                continue
            if not _is_text(full):
                continue
            try:
                if os.path.getsize(full) > 2 * 1024 * 1024:
                    continue
                with open(full, encoding="utf-8", errors="replace") as fh:
                    scanned += 1
                    for lineno, line in enumerate(fh, 1):
                        if rx.search(line):
                            hits.append({"file": os.path.relpath(full, path).replace("\\", "/"),
                                         "line": lineno, "text": line.strip()[:240]})
                            if len(hits) >= MAX_GREP_HITS:
                                break
            except OSError:
                continue
        if scanned >= MAX_GREP_FILES or len(hits) >= max(1, int(limit)):
            break
    return {"ok": True, "pattern": pattern, "ext": want or "*", "files_scanned": scanned,
            "hits": hits[: max(1, int(limit or 20))], "hit_count": len(hits)}


def op_tree(slug: str, depth: int = 2) -> dict:
    path = locate(slug)
    if not path:
        return {"ok": False, "present": False, "reason": "not cloned"}
    depth = max(1, min(int(depth or 2), 4))
    nodes, total = [], 0
    root_len = len(os.path.realpath(path)) + 1
    for dirpath, dirnames, filenames in os.walk(path):
        dirnames[:] = sorted(d for d in dirnames
                             if d not in (".git", "node_modules", "__pycache__", ".venv"))
        rel = os.path.relpath(dirpath, path)
        level = 0 if rel == "." else rel.count(os.sep) + 1
        if level >= depth:
            dirnames[:] = []
            continue
        for name in sorted(dirnames)[:40]:
            nodes.append({"path": os.path.join(rel, name).replace(".\\", "").replace("\\", "/"),
                          "dir": True})
            total += 1
        for name in sorted(filenames)[:40]:
            nodes.append({"path": os.path.join(rel, name).replace(".\\", "").replace("\\", "/"),
                          "dir": False})
            total += 1
        if total >= MAX_TREE_NODES:
            break
    del root_len
    return {"ok": True, "depth": depth, "count": total, "nodes": nodes[:MAX_TREE_NODES]}


_OPS = {"info": lambda s, **kw: op_info(s),
        "bundle": lambda s, **kw: op_bundle(s),
        "status": lambda s, **kw: op_status(s),
        "scan": lambda s, **kw: scan(s, rescan=bool(kw.get("rescan"))),
        "list": lambda s, **kw: op_list(s, rel=kw.get("path") or kw.get("rel") or ""),
        "read": lambda s, **kw: op_read(s, rel=kw.get("path") or kw.get("rel") or "",
                                        max_bytes=kw.get("max_bytes") or 60_000),
        "grep": lambda s, **kw: op_grep(s, pattern=kw.get("pattern") or "",
                                        ext=kw.get("ext") or "",
                                        limit=kw.get("limit") or 20),
        "tree": lambda s, **kw: op_tree(s, depth=kw.get("depth") or 2)}


def dispatch(slug: str, op: str = "info", **kw) -> dict:
    """Ek hi entry point — har repo tool isi ko call karta hai."""
    fn = _OPS.get((op or "info").strip().lower())
    if fn is None:
        return {"ok": False, "error": "unknown op %r" % op,
                "ops": sorted(_OPS)}
    try:
        return fn(slug, **kw)
    except PermissionError as exc:
        return {"ok": False, "error": str(exc), "blocked": True}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": "%s: %s" % (type(exc).__name__, exc)}


def coverage() -> dict:
    """Kitni repos actually present hain — live check (no cache)."""
    present, missing = [], []
    try:
        rows = _engine().parse_list()
    except Exception:  # noqa: BLE001
        return {"ok": False, "error": "list not readable"}
    for row in rows:
        (present if locate(row["slug"]) else missing).append(row["slug"])
    return {"ok": True, "total": len(rows), "present": len(present),
            "missing": len(missing), "present_slugs": present,
            "missing_slugs": missing, "checked_at": time.strftime("%Y-%m-%dT%H:%M:%S")}
