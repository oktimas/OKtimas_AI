# -*- coding: utf-8 -*-
"""Delete junk clone folders from D:\\OKTIMAS_REPOS (Hassan approved 2026-12-10).

A folder is deleted only when one of these is true:
  * it is NOT a repo in docs/oktimas_repo_queue.json  (orphan), or
  * it has no `.git` folder inside (incomplete / failed clone).

Never deleted: any queue repo that has `.git`, dot-folders (`.git_tmp`, ...),
anything outside D:\\OKTIMAS_REPOS.

Usage:
    python -B scripts/prune_d_orphan_clones.py --dry-run
    python -B scripts/prune_d_orphan_clones.py --apply
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUEUE = os.path.join(BASE, "docs", "oktimas_repo_queue.json")
ROOT = r"D:\OKTIMAS_REPOS"
LOG = os.path.join(BASE, "docs", "d_prune_2026-12-10.log")


def plan():
    queue = json.load(open(QUEUE, encoding="utf-8"))
    known = {(e.get("repo") or "").replace("/", "__").lower()
             for e in queue if e.get("repo")}
    out = []
    for name in sorted(os.listdir(ROOT)):
        path = os.path.join(ROOT, name)
        if not os.path.isdir(path) or name.startswith("."):
            continue
        has_git = os.path.isdir(os.path.join(path, ".git"))
        if name.lower() in known and has_git:
            continue
        reason = "no_git" if name.lower() in known else "not_in_queue"
        out.append((path, reason))
    return out


def main():
    apply = "--apply" in sys.argv
    items = plan()
    print("folders to remove: %d (not_in_queue %d, no_git %d)" % (
        len(items), sum(1 for _p, r in items if r == "not_in_queue"),
        sum(1 for _p, r in items if r == "no_git")))
    if not apply:
        for p, r in items[:10]:
            print("  dry", r, p)
        return 0
    done = failed = 0
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write("# prune run %s\n" % time.strftime("%Y-%m-%d %H:%M:%S"))
        for path, reason in items:
            try:
                shutil.rmtree(path)
                done += 1
                fh.write("DEL %-13s %s\n" % (reason, path))
            except Exception as exc:  # noqa: BLE001
                failed += 1
                fh.write("KEEP %-13s %s (%s)\n" % (reason, path, exc))
            if done % 100 == 0 and done:
                print("removed %d ..." % done, flush=True)
    print("removed %d, failed/kept %d (log: docs/d_prune_2026-12-10.log)"
          % (done, failed))
    return 0


if __name__ == "__main__":
    sys.exit(main())
