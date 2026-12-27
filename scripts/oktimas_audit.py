# -*- coding: utf-8 -*-
"""OKTIMAS AUDIT — "kya error hai, kya fizool hai, kya basic hai" ka proof.

Report (default) — kuch delete nahi hota:
  1. EMPTY files (0 bytes)
  2. TEMP/junk patterns root me (_tmp*, .tmp*, *.erc, *_out/, _runner*.log …)
  3. DUPLICATE integration modules (same slug, *_2 etc.)
  4. BIG files (>2 MB) jo repo me na hon
  5. Tool census problems (agar data/tool_census.json mojood ho)
  6. Broken imports (brain.doctor style quick probe nahi — census use karo)

Clean (--clean) — sirf JUNK list ko `_archive/oktimas_audit_<date>/` me move
karta hai (delete nahi; wapas restore ho sakta hai).

Usage:
    python scripts/oktimas_audit.py
    python scripts/oktimas_audit.py --clean
    python scripts/oktimas_audit.py --json data/oktimas_audit.json
"""
from __future__ import annotations

import fnmatch
import json
import os
import re
import shutil
import sys
import time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

JUNK_PATTERNS = [
    "_tmp*", ".tmp*", "*.erc", "*.onedrive-backup", "null", "temp",
    "temp-*", "_runner*.log", "_runner*.err", "_scan*.out", "_scan*.err",
    "_suite_failures.json", "_missing_ops*.txt", "_probe_writers.py",
    "_run_until_complete.log", "run_tests.log", "run_tests_*.log",
    "_t_*.log", "_final_verify_complete2.err", "run_tests.erc",
    ".tmp_b3.py", ".tmp_scan.py",
]
JUNK_DIRS = ["run_tests_out", "suite_details_out", "problem_out", "__main___out"]
KEEP = {"temp", "null"}  # data files ho sakte hain — clean me bhi nipta na karo


def _size(path: str) -> int:
    try:
        if os.path.isfile(path):
            return os.path.getsize(path)
        total = 0
        for root, _dirs, files in os.walk(path):
            for f in files:
                try:
                    total += os.path.getsize(os.path.join(root, f))
                except OSError:
                    pass
        return total
    except OSError:
        return 0


def find_junk() -> list[dict]:
    out = []
    for name in sorted(os.listdir(BASE)):
        path = os.path.join(BASE, name)
        if os.path.isdir(path):
            if name in JUNK_DIRS:
                out.append({"path": path, "name": name, "bytes": _size(path),
                            "why": "test output dir (regenerable)"})
            continue
        if any(fnmatch.fnmatch(name, pat) for pat in JUNK_PATTERNS):
            if name in KEEP:
                continue
            out.append({"path": path, "name": name, "bytes": _size(path),
                        "why": "temp/junk artifact"})
    return out


def find_empty() -> list[dict]:
    out = []
    for root, dirs, files in os.walk(BASE):
        dirs[:] = [d for d in dirs if d not in (".git", "node_modules", "__pycache__",
                                                ".pytest_cache", "_archive", "browser_profile")]
        for f in files:
            if not (f.endswith(".py") or f.endswith(".md")):
                continue
            p = os.path.join(root, f)
            try:
                if os.path.getsize(p) == 0:
                    out.append({"path": p, "name": f})
            except OSError:
                pass
    return out


DUP_RE = re.compile(r"^(?P<base>.+?)(?:_(\d+))?_integration\.py$")


def find_dupes() -> list[dict]:
    tools_dir = os.path.join(BASE, "tools")
    groups: dict[str, list[str]] = {}
    if not os.path.isdir(tools_dir):
        return []
    for name in os.listdir(tools_dir):
        m = DUP_RE.match(name)
        if not m:
            continue
        groups.setdefault(m.group("base"), []).append(name)
    out = []
    for base, files in groups.items():
        if len(files) > 1:
            out.append({"base": base, "files": sorted(files)})
    return out


def find_big() -> list[dict]:
    out = []
    for root, dirs, files in os.walk(BASE):
        dirs[:] = [d for d in dirs if d not in (".git", "node_modules", "_archive")]
        for f in files:
            p = os.path.join(root, f)
            try:
                size = os.path.getsize(p)
            except OSError:
                continue
            if size > 2 * 1024 * 1024:
                out.append({"path": os.path.relpath(p, BASE), "mb": round(size / 1048576, 1)})
    out.sort(key=lambda r: -r["mb"])
    return out[:40]


def census_problems() -> dict:
    path = os.path.join(BASE, "data", "tool_census.json")
    if not os.path.isfile(path):
        return {"note": "census nahi chala"}
    with open(path, encoding="utf-8") as fh:
        d = json.load(fh)
    return {"total": d.get("total"), "status": d.get("status"),
            "problems": len(d.get("problems") or [])}


def main(argv: list[str]) -> int:
    junk = find_junk()
    empty = find_empty()
    dupes = find_dupes()
    big = find_big()
    census = census_problems()

    junk_mb = round(sum(j["bytes"] for j in junk) / 1048576, 2)
    print("=" * 70)
    print(" OKTIMAS AUDIT — kya error / fizool / basic hai")
    print("=" * 70)
    print(f" junk files/dirs     : {len(junk)} ({junk_mb} MB)")
    print(f" empty code files    : {len(empty)}")
    print(f" duplicate kits      : {len(dupes)}")
    print(f" big files (>2MB)    : {len(big)}")
    print(f" tool census         : {census}")
    print("-" * 70)
    if junk:
        print(" JUNK (clean candidate):")
        for j in junk[:25]:
            print(f"   {j['name']:<42} {j['bytes']/1024:8.1f} KB  {j['why']}")
    if dupes[:8]:
        print(" DUPLICATE kits (pehla 8):")
        for d in dupes[:8]:
            print(f"   {d['base']}: {', '.join(d['files'])}")
    if empty[:10]:
        print(" EMPTY files (pehla 10):")
        for e in empty[:10]:
            print(f"   {os.path.relpath(e['path'], BASE)}")

    payload = {"generated": time.strftime("%Y-%m-%dT%H:%M:%S"), "junk": junk,
               "empty": [os.path.relpath(e["path"], BASE) for e in empty],
               "dupes": dupes, "big": big, "census": census}
    if "--json" in argv:
        out = argv[argv.index("--json") + 1]
        os.makedirs(os.path.dirname(os.path.join(BASE, out)) or BASE, exist_ok=True)
        with open(os.path.join(BASE, out), "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=1, ensure_ascii=False)
        print("wrote", out)

    if "--clean" in argv:
        stamp = time.strftime("%Y-%m-%d")
        dest = os.path.join(BASE, "_archive", f"oktimas_audit_{stamp}")
        os.makedirs(dest, exist_ok=True)
        moved = 0
        for j in junk:
            target = os.path.join(dest, j["name"])
            try:
                if os.path.isdir(j["path"]):
                    shutil.move(j["path"], target)
                else:
                    shutil.move(j["path"], target)
                moved += 1
            except Exception as exc:  # noqa: BLE001
                print(f"   skip {j['name']}: {type(exc).__name__}")
        print(f"\nclean: {moved}/{len(junk)} items -> _archive/oktimas_audit_{stamp}/ (delete nahi, move)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
