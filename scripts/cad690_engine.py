# -*- coding: utf-8 -*-
"""CAD-690 engine — Hassan ki 690-repo list ka single source of truth.

Ye module sirf facts deta hai (koi clone nahi karta, koi file delete nahi karta):

  * parse_list()   -> 690 rows  {n, label, url, owner, repo, slug}
  * HOMES          -> jahan bhi clone ho sakta hai (workspace + D:/F:)
  * classify()     -> CLONED / SOURCE_NO_GIT / MISSING  (asli evidence ke sath)
  * scan_repo()    -> language mix, entry points, tests, LICENSE (SPDX)
  * snapshot()     -> poore 690 ka status dict (audit + adapters dono use karte hain)

List file: docs/repo_queue_parts/batch_cad690_list_2026-12-07.txt
Format:   "115. OpenMDAO: https://github.com/OpenMDAO/OpenMDAO"
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import time
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIST_PATH = os.path.join(ROOT, "docs", "repo_queue_parts",
                         "batch_cad690_list_2026-12-07.txt")
STATE_PATH = os.path.join(ROOT, "brain", "data", "cad690_state.json")
AUDIT_DIR = os.path.join(ROOT, "docs", "repo_queue_parts")

# Pehla home jahan match mile wahi jeetta hai (workspace pehle, phir drives).
# 2026-12-20: USB kabhi F: kabhi E: hota hai, is liye dono + C:\OKTIMAS_REPOS.
HOMES = [
    os.path.join(ROOT, "repos", "cad690"),
    os.path.join(ROOT, "repos"),
    r"D:\OKTIMAS_REPOS",
    r"E:\OKTIMAS_REPOS",
    r"F:\OKTIMAS_REPOS",
    r"C:\OKTIMAS_REPOS",
]

# Line format: "12. BOLTS: https://github.com/... (check karo)" — trailing note allowed.
LINE_RE = re.compile(r"^\s*(\d+)\s*[.)]\s*(.+?)\s*:\s*(https?://\S+)(.*)$")

MANIFESTS = ("pyproject.toml", "setup.py", "setup.cfg", "package.json",
             "go.mod", "Cargo.toml", "pom.xml", "build.gradle", "CMakeLists.txt",
             "Makefile", "meson.build", "Dockerfile", "environment.yml")
TEST_DIRS = ("tests", "test", "spec", "__tests__", "t")
EXT_LANG = {".py": "python", ".js": "javascript", ".ts": "typescript",
            ".tsx": "typescript", ".jsx": "javascript", ".go": "go",
            ".rs": "rust", ".java": "java", ".rb": "ruby", ".php": "php",
            ".c": "c", ".h": "c", ".cc": "cpp", ".cpp": "cpp", ".hpp": "cpp",
            ".cs": "csharp", ".kt": "kotlin", ".swift": "swift", ".lua": "lua",
            ".sh": "shell", ".jl": "julia", ".R": "r", ".scala": "scala",
            ".m": "matlab", ".f90": "fortran", ".f": "fortran", ".cu": "cuda",
            ".sql": "sql", ".zig": "zig", ".nim": "nim", ".dart": "dart"}

LIC_PAT = (
    ("AGPL-3.0", r"GNU AFFERO GENERAL PUBLIC LICENSE"),
    ("LGPL-3.0", r"GNU LESSER GENERAL PUBLIC LICENSE[\s\S]{0,200}Version 3"),
    ("LGPL-2.1", r"GNU LESSER GENERAL PUBLIC LICENSE[\s\S]{0,200}Version 2\.1"),
    ("GPL-3.0", r"GNU GENERAL PUBLIC LICENSE[\s\S]{0,200}Version 3"),
    ("GPL-2.0", r"GNU GENERAL PUBLIC LICENSE[\s\S]{0,200}Version 2"),
    ("Apache-2.0", r"Apache License[\s\S]{0,80}Version 2\.0"),
    ("MPL-2.0", r"Mozilla Public License[\s\S]{0,80}(Version )?2\.0"),
    ("MIT", r"Permission is hereby granted, free of charge"),
    ("BSD-3-Clause", r"Redistribution and use in source and binary forms[\s\S]{0,400}Neither the name"),
    ("BSD-2-Clause", r"Redistribution and use in source and binary forms"),
    ("ISC", r"Permission to use, copy, modify, and(\s*or)? distribute this software"),
    ("Unlicense", r"This is free and unencumbered software released into the public domain"),
    ("CC0-1.0", r"CC0 1\.0 Universal"),
    ("CC-BY-4.0", r"Creative Commons Attribution 4\.0"),
    ("EPL-2.0", r"Eclipse Public License - v 2\.0"),
    ("Artistic-2.0", r"The Artistic License 2\.0"),
    ("Zlib", r"This software is provided 'as-is'"),
    ("BSL-1.0", r"Boost Software License"),
)


# ----------------------------------------------------------------- list parsing
def parse_list(path: str = LIST_PATH) -> list:
    rows = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            m = LINE_RE.match(raw)
            if not m:
                continue
            n, label, url = m.group(1), m.group(2).strip(), m.group(3).strip()
            tail = (m.group(4) or "").strip()
            url = url.rstrip(".,);")
            owner, _, name = url.split("github.com/", 1)[1].partition("/")
            name = name.split("/")[0].split("#")[0].split("?")[0]
            if not owner or not name:
                continue
            rows.append({"n": int(n), "label": label, "url": url,
                         "owner": owner, "repo": name,
                         "slug": ("%s__%s" % (owner, name)).lower(),
                         "verify_requested": "check" in tail.lower()})
    rows.sort(key=lambda r: r["n"])
    return rows


def by_slug(path: str = LIST_PATH) -> dict:
    return {r["slug"]: r for r in parse_list(path)}


# --------------------------------------------------------------- classification
def _has_files(path: str, limit: int = 200) -> int:
    """Count files (bounded walk) — 0 means empty/broken clone.

    Cap chhota rakha gaya hai: presence check ke liye 200 files kaafi hain aur
    OneDrive par poora walk bohot slow hota hai (2026-12-10 measured).
    """
    seen = 0
    for dirpath, dirnames, filenames in os.walk(path):
        dirnames[:] = [d for d in dirnames if d != ".git"]
        seen += len(filenames)
        if seen >= limit:
            return seen
    return seen


_CLASSIFY_CACHE: dict = {}


def clear_cache() -> None:
    _CLASSIFY_CACHE.clear()


def clone_path(slug: str, home: str) -> str:
    return os.path.join(home, slug)


def classify(slug: str, homes=None, use_cache: bool = True) -> dict:
    """Best evidence jeetta hai: CLONED > SOURCE_NO_GIT > REFS_ONLY > MISSING.

    (2026-12-10: parallel maintenance ne D: par kuch `.git` dirs strip kar diye
    thay — is liye ab HOME order par nahi, STATUS priority par faisla hota hai.)
    """
    key = (slug, tuple(homes) if homes else None)
    if use_cache and key in _CLASSIFY_CACHE:
        return _CLASSIFY_CACHE[key]
    homes = HOMES if homes is None else homes
    rank = {"CLONED": 3, "SOURCE_NO_GIT": 2, "REFS_ONLY": 1}
    best = None
    for home in homes:
        path = clone_path(slug, home)
        if not os.path.isdir(path):
            continue
        git = os.path.isdir(os.path.join(path, ".git"))
        files = _has_files(path)
        if git and files:
            result = {"status": "CLONED", "path": path, "home": home,
                      "has_git": True, "files": files}
        elif files:
            result = {"status": "SOURCE_NO_GIT", "path": path, "home": home,
                      "has_git": False, "files": files}
        elif git:
            git_dir = os.path.join(path, ".git")
            if not os.path.isfile(os.path.join(git_dir, "HEAD")):
                continue          # adhoora/broken shell — clone dobara chahiye
            result = {"status": "REFS_ONLY", "path": path, "home": home,
                      "has_git": True, "files": 0}
        else:
            continue
        if best is None or rank[result["status"]] > rank[best["status"]]:
            best = result
        if best["status"] == "CLONED":
            break
    if best is None:
        best = {"status": "MISSING", "path": "", "home": "",
                "has_git": False, "files": 0}
    _CLASSIFY_CACHE[key] = best
    return best


# ------------------------------------------------------------------- repo scan
def detect_license(root: str) -> dict:
    try:
        names = sorted(os.listdir(root))
    except OSError:
        return {"spdx": "unknown", "file": ""}
    for name in names:
        low = name.lower()
        if not low.startswith(("licen", "copying", "licence")):
            continue
        if not os.path.isfile(os.path.join(root, name)):
            continue
        try:
            text = open(os.path.join(root, name), encoding="utf-8",
                        errors="replace").read(6000)
        except OSError:
            continue
        for spdx, pat in LIC_PAT:
            if re.search(pat, text, re.IGNORECASE):
                return {"spdx": spdx, "file": name}
        return {"spdx": "unrecognised", "file": name}
    return {"spdx": "no_license_file", "file": ""}


def scan_repo(path: str, max_files: int = 2500, max_seconds: float = 12.0) -> dict:
    """Real facts from the working tree (no guessing).

    Budget: max_files aur max_seconds — OneDrive/IO storm me poora walk hours le
    leta hai (2026-12-10 measured), is liye scan time-boxed hai. `partial: True`
    ka matlab hai ke counts poore tree ke nahi, sample ke hain — report me wahi
    sach likha jata hai.
    """
    langs = Counter()
    files = 0
    size = 0
    partial = False
    t0 = time.time()
    for dirpath, dirnames, filenames in os.walk(path):
        dirnames[:] = [d for d in dirnames
                       if d not in (".git", "node_modules", "dist", "build",
                                    "__pycache__", ".venv", "venv")]
        for fn in filenames:
            files += 1
            try:
                size += os.path.getsize(os.path.join(dirpath, fn))
            except OSError:
                pass
            lang = EXT_LANG.get(os.path.splitext(fn)[1])
            if lang:
                langs[lang] += 1
        if files > max_files:
            partial = True
            break
        if time.time() - t0 > max_seconds:
            partial = True
            break
    entry = [m for m in MANIFESTS if os.path.exists(os.path.join(path, m))]
    tests = [t for t in TEST_DIRS if os.path.isdir(os.path.join(path, t))]
    head = ""
    try:
        p = subprocess.run(["git", "-C", path, "rev-parse", "--short", "HEAD"],
                           capture_output=True, text=True, timeout=20)
        head = p.stdout.strip() if p.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        pass
    readme = 0
    for name in ("README.md", "readme.md", "README.rst", "README.txt", "README"):
        p = os.path.join(path, name)
        if os.path.isfile(p):
            readme = os.path.getsize(p)
            break
    return {"files": files, "size_mb": round(size / 2 ** 20, 1),
            "languages": [k for k, _ in langs.most_common(6)],
            "entry_points": entry, "test_dirs": tests,
            "readme_bytes": readme, "head": head,
            "partial": partial, "license": detect_license(path)}


# -------------------------------------------------------------------- snapshot
def snapshot(regen_scan: bool = False) -> dict:
    """Poore list ka verified status. Cached scan facts reuse karta hai."""
    rows = parse_list()
    cache = {}
    if os.path.isfile(STATE_PATH):
        try:
            with open(STATE_PATH, encoding="utf-8") as fh:
                cache = json.load(fh).get("repos", {})
        except (OSError, json.JSONDecodeError):
            cache = {}
    out = {"generated": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "total": len(rows),
           "repos": {}}
    for row in rows:
        key = row["slug"]
        old = cache.get(key) or {}
        found = classify(key)
        entry = dict(row)
        entry.update({"status": found["status"], "clone_path": found["path"],
                      "has_git": found["has_git"], "files": found["files"]})
        scanned = old.get("scan") or {}
        if found["status"] != "MISSING":
            if regen_scan or not scanned or old.get("scan_path") != found["path"]:
                try:
                    scanned = scan_repo(found["path"])
                except OSError:
                    scanned = {}
            entry["scan_path"] = found["path"]
            entry["scan"] = scanned
        out["repos"][key] = entry
    counts = Counter(v["status"] for v in out["repos"].values())
    out["counts"] = dict(counts)
    return out


def save_snapshot(snap: dict) -> None:
    os.makedirs(os.path.dirname(STATE_PATH), exist_ok=True)
    tmp = STATE_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(snap, fh, ensure_ascii=False, indent=0, sort_keys=True)
    os.replace(tmp, STATE_PATH)


def load_snapshot() -> dict:
    if not os.path.isfile(STATE_PATH):
        return {}
    try:
        with open(STATE_PATH, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, json.JSONDecodeError):
        return {}


if __name__ == "__main__":
    rows = parse_list()
    print("rows:", len(rows), "unique slugs:", len({r['slug'] for r in rows}))
    print("first:", rows[0])
    print("last :", rows[-1])
