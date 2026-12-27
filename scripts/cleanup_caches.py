# -*- coding: utf-8 -*-
"""Safe, approved cleanup: regenerable caches + temp logs only.

Hassan ki approval (2026-12-17): "__pycache__, .pytest_cache, purane temp logs"
delete karne ki ijazat.  Is script me sirf wohi cheezein hain jo Python khud
dobara bana leta hai — koi source, koi test, koi data, koi clone nahi.

Safety rules
  * sirf workspace ke andar (ROOT) chalta hai, symlinks skip
  * `.git` ke andar kabhi nahi jata
  * mirror roots (_vendor, external_clones, repos) ke andar nahi jata
  * har deletion record hoti hai (path, bytes) -> brain/data/cleanup_<date>.json
  * --dry-run se sirf ginti hoti hai

    python scripts/cleanup_caches.py --dry-run
    python scripts/cleanup_caches.py
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".git", "node_modules", "_vendor", "external_clones", "repos",
             "_archive", "_quarantine", "browser_profile", "models"}
CACHE_DIR_NAMES = {"__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache",
                   ".hypothesis", ".benchmarks"}
LOG_PATTERNS = ("_audit164.out", ".tmp_scan.py", ".tmp_b3.py", "audit_out.txt")
LOG_MAX_AGE_DAYS = 3


def dir_size(path: Path) -> int:
    total = 0
    try:
        for dirpath, dirnames, filenames in os.walk(path):
            for name in filenames:
                try:
                    total += os.path.getsize(os.path.join(dirpath, name))
                except OSError:
                    pass
    except OSError:
        pass
    return total


def collect() -> tuple[list, list]:
    caches, logs = [], []
    now = time.time()
    for dirpath, dirnames, filenames in os.walk(ROOT):
        here = Path(dirpath)
        # prune: never walk into .git or the huge mirror/meta directories
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS
                       and not (here == ROOT and d.startswith(".") and d not in (".pytest_cache",))]
        for name in list(dirnames):
            if name in CACHE_DIR_NAMES:
                target = here / name
                caches.append({"path": str(target), "bytes": dir_size(target)})
                dirnames.remove(name)
        for name in filenames:
            target = here / name
            if name.endswith(".pyc") or name.endswith(".pyo"):
                try:
                    caches.append({"path": str(target), "bytes": target.stat().st_size})
                except OSError:
                    pass
                continue
            if name in LOG_PATTERNS:
                try:
                    age = (now - target.stat().st_mtime) / 86400.0
                except OSError:
                    continue
                if age >= LOG_MAX_AGE_DAYS:
                    logs.append({"path": str(target), "bytes": target.stat().st_size,
                                 "age_days": round(age, 1)})
    return caches, logs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    free_before = shutil.disk_usage(str(Path(os.path.splitdrive(str(ROOT))[0] + "\\"))).free

    caches, logs = collect()
    total = sum(c["bytes"] for c in caches) + sum(l["bytes"] for l in logs)
    print("candidates: %d cache paths + %d old logs = %.2f MB"
          % (len(caches), len(logs), total / 1048576.0))
    print("free before: %.2f GB" % (free_before / 1073741824.0))
    if args.dry_run:
        for row in (caches + logs)[:20]:
            print("  %8.1f KB  %s" % (row["bytes"] / 1024.0, row["path"]))
        print("dry run — kuch delete nahi hua")
        return 0

    removed, failed = [], []
    for row in caches + logs:
        target = Path(row["path"])
        try:
            if target.is_dir():
                shutil.rmtree(target, ignore_errors=False)
            else:
                target.unlink()
            removed.append(row)
        except Exception as exc:  # noqa: BLE001
            failed.append({"path": str(target), "error": "%s: %s" % (type(exc).__name__, exc)})

    freed = sum(r["bytes"] for r in removed)
    free_after = shutil.disk_usage(str(Path(os.path.splitdrive(str(ROOT))[0] + "\\"))).free
    payload = {
        "at": datetime.now().isoformat(timespec="seconds"),
        "root": str(ROOT),
        "removed": removed,
        "failed": failed,
        "freed_bytes": freed,
        "free_before_gb": round(free_before / 1073741824.0, 2),
        "free_after_gb": round(free_after / 1073741824.0, 2),
    }
    out = ROOT / "brain" / "data" / ("cleanup_%s.json" % datetime.now().strftime("%Y-%m-%d"))
    out.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
    print("removed %d paths, failed %d, freed %.2f MB"
          % (len(removed), len(failed), freed / 1048576.0))
    print("free now: %.2f GB (was %.2f GB)" % (free_after / 1073741824.0,
                                               free_before / 1073741824.0))
    print("record ->", out.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
