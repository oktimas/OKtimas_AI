# -*- coding: utf-8 -*-
"""Task library expansion: seal the full core216 suite + private held-out file.

Single source of truth is now `benchmarks.task_library.all_tasks_all()` (starter
+ waves 2/3/4).  This script validates the merged suite and writes:
  * benchmarks/task_library.json          (core216, hashes included)
  * benchmarks/task_library_private.json  (10 held-out tasks, never published)

    python scripts/expand_task_library.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from benchmarks.core.schema import TASK_LIBRARY, task_hash  # noqa: E402
from benchmarks.task_library import (                         # noqa: E402
    all_tasks_all, private_tasks, seal)

PRIVATE_FILE = os.path.join(os.path.dirname(TASK_LIBRARY),
                            "task_library_private.json")

REQUIRED = ("id", "category", "difficulty", "setup", "instructions",
            "time_budget_s", "token_budget", "grader", "grading", "expected")


def main() -> int:
    tasks = all_tasks_all()
    ids = [t["id"] for t in tasks]
    dupes = {i for i in ids if ids.count(i) > 1}
    if dupes:
        print("DUPLICATE ids:", sorted(dupes)[:6])
        return 1
    bad = [t["id"] for t in tasks if any(k not in t for k in REQUIRED)]
    if bad:
        print("SCHEMA missing:", bad[:6])
        return 1
    cats = {}
    for t in tasks:
        cats[t["category"]] = cats.get(t["category"], 0) + 1
    payload = seal()
    print("SEALED: %d tasks (%s)" % (len(tasks), payload["season"]))
    print("categories:", cats)
    priv = private_tasks()
    ppayload = {"season": "private-heldout-2026-12-03", "count": len(priv),
                "tasks": [{**t, "hash": task_hash(
                    {k: v for k, v in t.items() if k != "hash"})}
                          for t in priv]}
    with open(PRIVATE_FILE, "w", encoding="utf-8") as fh:
        json.dump(ppayload, fh, ensure_ascii=False, indent=1)
    print("PRIVATE held-out: %d tasks -> %s (never published)"
          % (len(priv), os.path.basename(PRIVATE_FILE)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
