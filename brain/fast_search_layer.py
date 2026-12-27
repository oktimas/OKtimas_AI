# -*- coding: utf-8 -*-
r"""Fast Search Layer — native stdlib port of ripgrep patterns.

Upstream: BurntSushi/ripgrep — MIT/Unlicense (dual); verbatim license in
``external/fast_search/LICENSE_ripgrep.txt`` with ``ORIGIN.md``.

Reconstruction 2026-11-30, repo #74. Ported pattern: recursive regex/literal
file search with include/exclude globs, hidden-file control, max-hits,
context lines, and JSONL match records — all in pure stdlib Python. No
subprocess, no rg binary, no network. Never raises.
"""
from __future__ import annotations

import fnmatch
import hashlib
import json
import os
import re
import time
from typing import Any, Iterable

_VERSION = "1.0.0"
_UPSTREAM = "BurntSushi/ripgrep"
_LICENSE = "MIT/Unlicense"

_BASE = os.environ.get(
    "OKTIMAS_FAST_SEARCH_DIR",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"),
)
_AUDIT = os.path.join(_BASE, "fast_search_audit.jsonl")

_SECRET_RE = re.compile(
    r"(sk-[A-Za-z0-9_\-]{8,}|ghp_[A-Za-z0-9]{8,}|AKIA[A-Z0-9]{8,}"
    r"|Bearer\s+[A-Za-z0-9._\-]{8,}"
    r"|(?:api[_-]?key|token|secret)=[A-Za-z0-9._\-]{8,})",
    re.IGNORECASE,
)
_DEFAULT_EXCLUDE_DIRS = {
    ".git", ".hg", ".svn", "__pycache__", "node_modules", ".venv", "venv",
    ".mypy_cache", ".pytest_cache", ".ruff_cache", "dist", "build",
}


def _redact(value: Any) -> str:
    return _SECRET_RE.sub(lambda m: m.group(0)[:4] + "***MASKED***", str(value))[:300]


def _stamp() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def _audit(act: str, detail: Any = "") -> None:
    try:
        os.makedirs(_BASE, exist_ok=True)
        body = {"ts": _stamp(), "act": _redact(act)[:80], "d": _redact(detail)}
        body["hash"] = hashlib.sha256(
            json.dumps(body, sort_keys=True).encode("utf-8")).hexdigest()
        with open(_AUDIT, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(body, ensure_ascii=False) + "\n")
    except OSError:
        pass


def _ok(op: str, **kw: Any) -> dict[str, Any]:
    out = {"ok": True, "op": op}
    out.update(kw)
    return out


def _err(op: str, reason: str) -> dict[str, Any]:
    return {"ok": False, "op": op, "error": _redact(reason)}


def _safe_root(root: str) -> str:
    r = os.path.abspath(str(root or "."))
    if not os.path.isdir(r):
        raise ValueError("root must be an existing directory")
    return r


def _glob_match(name: str, patterns: Iterable[str]) -> bool:
    return any(fnmatch.fnmatch(name, p) for p in patterns if p)


def _split_globs(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, (list, tuple)):
        return [str(x).strip() for x in value if str(x).strip()]
    return [x.strip() for x in str(value).replace(";", ",").split(",") if x.strip()]


def _iter_files(root: str, include: list[str], exclude: list[str],
                hidden: bool, max_files: int) -> Iterable[str]:
    count = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(
            d for d in dirnames
            if (hidden or not d.startswith("."))
            and d not in _DEFAULT_EXCLUDE_DIRS
            and not _glob_match(d, exclude)
        )
        for fn in sorted(filenames):
            if not hidden and fn.startswith("."):
                continue
            if include and not _glob_match(fn, include):
                continue
            if exclude and _glob_match(fn, exclude):
                continue
            path = os.path.join(dirpath, fn)
            yield path
            count += 1
            if count >= max_files:
                return


def search(pattern: str, root: str = ".", include: Any = None,
           exclude: Any = None, literal: bool = False,
           case_sensitive: bool = True, hidden: bool = False,
           max_hits: int = 100, max_files: int = 2000,
           context: int = 0) -> dict[str, Any]:
    """Search files recursively for pattern/literal text."""
    pat = str(pattern or "")
    if not pat:
        raise ValueError("pattern must not be empty")
    if len(pat) > 2000:
        raise ValueError("pattern too long")
    base = _safe_root(root)
    inc = _split_globs(include)
    exc = _split_globs(exclude)
    hits_cap = max(1, min(int(max_hits), 1000))
    files_cap = max(1, min(int(max_files), 20000))
    ctx = max(0, min(int(context), 5))
    flags = 0 if case_sensitive else re.IGNORECASE
    rx = re.compile(re.escape(pat) if literal else pat, flags)
    hits: list[dict[str, Any]] = []
    files_scanned = 0
    files_matched = 0
    for path in _iter_files(base, inc, exc, hidden, files_cap):
        files_scanned += 1
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                lines = fh.readlines()
        except OSError:
            continue
        matched_file = False
        for i, line in enumerate(lines):
            if not rx.search(line):
                continue
            matched_file = True
            start = max(0, i - ctx)
            end = min(len(lines), i + ctx + 1)
            hits.append({
                "path": os.path.relpath(path, base),
                "line": i + 1,
                "text": line.rstrip("\n\r")[:500],
                "context": [
                    {"line": j + 1, "text": lines[j].rstrip("\n\r")[:300]}
                    for j in range(start, end)
                ],
            })
            if len(hits) >= hits_cap:
                return {
                    "pattern": pat, "root": base, "hits": hits,
                    "count": len(hits), "files_scanned": files_scanned,
                    "files_matched": files_matched + 1, "truncated": True,
                }
        if matched_file:
            files_matched += 1
    return {
        "pattern": pat, "root": base, "hits": hits, "count": len(hits),
        "files_scanned": files_scanned, "files_matched": files_matched,
        "truncated": False,
    }


def files(root: str = ".", include: Any = None, exclude: Any = None,
          hidden: bool = False, max_files: int = 500) -> dict[str, Any]:
    base = _safe_root(root)
    inc = _split_globs(include)
    exc = _split_globs(exclude)
    cap = max(1, min(int(max_files), 10000))
    out = [os.path.relpath(p, base) for p in _iter_files(base, inc, exc, hidden, cap)]
    return {"root": base, "files": out, "count": len(out)}


def count(pattern: str, root: str = ".", **kw: Any) -> dict[str, Any]:
    r = search(pattern, root, max_hits=int(kw.get("max_hits", 1000)),
               max_files=int(kw.get("max_files", 5000)),
               include=kw.get("include"), exclude=kw.get("exclude"),
               literal=bool(kw.get("literal", False)),
               case_sensitive=bool(kw.get("case_sensitive", True)),
               hidden=bool(kw.get("hidden", False)))
    by_file: dict[str, int] = {}
    for h in r["hits"]:
        by_file[h["path"]] = by_file.get(h["path"], 0) + 1
    return {"pattern": pattern, "root": r["root"], "total": r["count"],
            "files": by_file, "files_scanned": r["files_scanned"],
            "truncated": r["truncated"]}


def events(limit: int = 20) -> dict[str, Any]:
    limit = max(1, min(int(limit), 200))
    rows = []
    try:
        with open(_AUDIT, "r", encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    try:
                        rows.append(json.loads(line))
                    except ValueError:
                        pass
    except OSError:
        pass
    return _ok("events", events=rows[-limit:], count=min(len(rows), limit))


def stats() -> dict[str, Any]:
    return _ok("stats", version=_VERSION, upstream=_UPSTREAM, license=_LICENSE)


def clean(confirm: str = "") -> dict[str, Any]:
    if confirm != "CLEAN ALL":
        return _err("clean", "confirm must be 'CLEAN ALL'")
    try:
        os.unlink(_AUDIT)
    except OSError:
        pass
    _audit("clean", "audit reset")
    return _ok("clean", cleaned=True)


def tool_fast_search(op: str = "check", pattern: str = "", root: str = ".",
                     include: Any = None, exclude: Any = None,
                     literal: bool = False, case_sensitive: bool = True,
                     hidden: bool = False, max_hits: int = 100,
                     max_files: int = 2000, context: int = 0,
                     limit: int = 20, confirm: str = "") -> dict[str, Any]:
    op = str(op or "check").strip().lower().replace("-", "_")
    try:
        if op in ("check", "version"):
            return _ok(op, version=_VERSION, upstream=_UPSTREAM, license=_LICENSE)
        if op in ("search", "grep", "rg"):
            r = search(pattern, root, include, exclude, literal,
                       case_sensitive, hidden, max_hits, max_files, context)
            _audit("search", f"hits={r['count']} files={r['files_scanned']}")
            return _ok("search", **r)
        if op in ("files", "list_files", "ls"):
            r = files(root, include, exclude, hidden, max_hits)
            _audit("files", f"count={r['count']}")
            return _ok("files", **r)
        if op in ("count", "count_matches"):
            r = count(pattern, root, include=include, exclude=exclude,
                      literal=literal, case_sensitive=case_sensitive,
                      hidden=hidden, max_hits=max_hits, max_files=max_files)
            _audit("count", f"total={r['total']}")
            return _ok("count", **r)
        if op in ("events", "audit"):
            return events(limit)
        if op == "stats":
            return stats()
        if op == "clean":
            return clean(confirm)
        return _err(op, f"unknown op: {op}")
    except Exception as exc:
        return _err(op, f"{type(exc).__name__}: {exc}")


def handle_fast_search_command(text: str, user_input: str = "") -> str:
    parts = str(text or "").split()
    op = parts[1] if len(parts) > 1 else "check"
    kv: dict[str, str] = {}
    for item in parts[2:]:
        if "=" in item:
            k, v = item.split("=", 1)
            kv[k.strip().lower()] = v.strip()
    kwargs: dict[str, Any] = {k: v for k, v in kv.items() if k in (
        "pattern", "root", "include", "exclude", "max_hits", "max_files",
        "context", "limit")}
    for key, cast in (("max_hits", int), ("max_files", int), ("context", int), ("limit", int)):
        if key in kwargs:
            try:
                kwargs[key] = cast(kwargs[key])
            except ValueError:
                return _redact(f"invalid {key}")
    for key in ("literal", "case_sensitive", "hidden"):
        if key in kv:
            kwargs[key] = kv[key].lower() in ("1", "true", "yes", "on")
    if op in ("search", "grep", "rg", "count", "count_matches") and "pattern" not in kwargs:
        kwargs["pattern"] = " ".join(x for x in parts[2:] if "=" not in x)
    return json.dumps(tool_fast_search(op=op, **kwargs), ensure_ascii=False)


__all__ = ["tool_fast_search", "handle_fast_search_command", "search", "files",
           "count", "events", "stats", "clean", "VERSION"]
VERSION = _VERSION
