# -*- coding: utf-8 -*-
"""Free disk space with a fixed, safe junk list (Hassan approved 2026-12-09).

Only these are touched:
  * project root `_*.log` and `docs/*.log` (run logs)
  * `oktimas_repo_queue.backup_*.json`, `oktimas_repo_queue.json.backup`
  * `__pycache__` folders under the project
  * `dist/`
  * files in the Windows user TEMP folder older than 7 days

Never touched: `.git`, `memory`, `brain`, `docs/*.json` (except the queue
backups), `repos`, `D:\\OKTIMAS_REPOS`, `.env`, secrets.

Usage:
    python -B scripts/cleanup_safe_junk_2026_12_09.py --dry-run
    python -B scripts/cleanup_safe_junk_2026_12_09.py --apply
"""
from __future__ import annotations

import os
import sys
import tempfile
import time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(BASE, "docs")
LOG = os.path.join(DOCS, "cleanup_2026-12-09.log")
KEEP_LOGS = {"b14_clone_2026-12-09.log", "b14_gates_clients_2026-12-09.log",
             "b14_gates_final_2026-12-09.log", "b14_gates_2026-12-09.log"}
SKIP_DIRS = {".git", "node_modules", "memory", "_archive", "browser_profile",
             "repos", "dist", ".freebuff"}


def size_of(path):
    if os.path.isfile(path):
        try:
            return os.path.getsize(path)
        except OSError:
            return 0
    total = 0
    for root, dirs, files in os.walk(path):
        for name in files:
            try:
                total += os.path.getsize(os.path.join(root, name))
            except OSError:
                pass
    return total


def collect():
    items = []
    for name in os.listdir(BASE):
        p = os.path.join(BASE, name)
        if name.startswith("_") and name.endswith(".log"):
            items.append(p)
        if name.startswith("oktimas_repo_queue") and (".backup" in name):
            items.append(p)
    for name in os.listdir(DOCS):
        if name.endswith(".log") and name not in KEEP_LOGS:
            items.append(os.path.join(DOCS, name))
    for root, dirs, _files in os.walk(BASE):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        if "__pycache__" in dirs:
            items.append(os.path.join(root, "__pycache__"))
            dirs.remove("__pycache__")
    dist = os.path.join(BASE, "dist")
    if os.path.isdir(dist):
        items.append(dist)
    cutoff = time.time() - 7 * 86400
    tmp = tempfile.gettempdir()
    try:
        for name in os.listdir(tmp):
            p = os.path.join(tmp, name)
            try:
                if os.path.getmtime(p) < cutoff:
                    items.append(p)
            except OSError:
                pass
    except OSError:
        pass
    # de-duplicate, parents before children is not needed for rm of a folder
    seen, out = set(), []
    for p in items:
        if p not in seen and os.path.exists(p):
            seen.add(p)
            out.append(p)
    return out


def rm(path):
    if os.path.isdir(path) and not os.path.islink(path):
        for root, dirs, files in os.walk(path, topdown=False):
            for name in files:
                try:
                    os.remove(os.path.join(root, name))
                except OSError:
                    pass
            for name in dirs:
                try:
                    os.rmdir(os.path.join(root, name))
                except OSError:
                    pass
        try:
            os.rmdir(path)
        except OSError:
            pass
    else:
        try:
            os.remove(path)
        except OSError:
            pass


def main():
    apply = "--apply" in sys.argv
    items = collect()
    rows = sorted(((size_of(p), p) for p in items), reverse=True)
    total = sum(s for s, _ in rows)
    print("items: %d | total: %.1f MB" % (len(rows), total / 1048576))
    for s, p in rows[:25]:
        print("  %8.1f MB  %s" % (s / 1048576, p))
    if not apply:
        print("dry run, nothing deleted")
        return 0
    freed = 0
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write("# cleanup run %s\n" % time.strftime("%Y-%m-%d %H:%M:%S"))
        for s, p in rows:
            rm(p)
            freed += s
            fh.write("%10.1f MB  %s\n" % (s / 1048576, p))
    print("deleted: %.1f MB" % (freed / 1048576))
    return 0


if __name__ == "__main__":
    sys.exit(main())
