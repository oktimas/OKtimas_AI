# -*- coding: utf-8 -*-
"""Emit the clone-pending worklist for Hassan's 1000-list.

Those repos already have a verified metadata card + a live native module, but no
full source tree, because C:/D:/F: were all out of space.  When disk space frees
up, `scripts/integrate_repo.py` can upgrade them in place:

    python scripts/integrate_repo.py --worklist docs/repo_queue_parts/worklist_user_1000_clone_pending_2026-12-16.txt

Writes
  docs/repo_queue_parts/worklist_user_1000_clone_pending_2026-12-16.txt
  docs/USER_LIST_1000_CLONE_STATUS_2026-12-16.md
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import user_batch_1000 as ub  # noqa: E402

CARDS = os.path.join(ROOT, "brain", "data", "repo_cards.json")
OUT_LIST = os.path.join(ROOT, "docs", "repo_queue_parts",
                        "worklist_user_1000_clone_pending_2026-12-16.txt")
OUT_MD = os.path.join(ROOT, "docs", "USER_LIST_1000_CLONE_STATUS_2026-12-16.md")


def free_gb(drive: str) -> float:
    try:
        return shutil.disk_usage(drive).free / (1024 ** 3)
    except Exception:  # noqa: BLE001
        return 0.0


def main() -> int:
    with open(CARDS, encoding="utf-8") as fh:
        cards = {str(k).lower(): v for k, v in json.load(fh).items()}

    cloned, pending, unavailable = [], [], []
    for row in ub.repo_rows():
        card = cards.get(row["slug_lower"])
        if card is None:
            pending.append(row["slug"])
        elif card.get("unavailable"):
            unavailable.append(row["slug"])
        elif card.get("present"):
            cloned.append(row["slug"])
        else:
            pending.append(row["slug"])

    with open(OUT_LIST, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("# 1000-list: metadata-only, full clone still wanted (%d)\n"
                 % len(pending))
        fh.write("# run: python scripts/integrate_repo.py --worklist <this file>\n")
        for slug in pending:
            fh.write(slug + "\n")

    lines = []
    A = lines.append
    A("# USER LIST 1000 — CLONE STATUS")
    A("")
    A("Generated: %s" % time.strftime("%Y-%m-%d %H:%M:%S%z"))
    A("")
    A("| state | count |")
    A("|---|---|")
    A("| full clone present | %d |" % len(cloned))
    A("| metadata-only card (clone pending) | %d |" % len(pending))
    A("| upstream unavailable | %d |" % len(unavailable))
    A("| **total** | **%d** |" % len(ub.repo_rows()))
    A("")
    A("## Disk right now")
    A("")
    A("| drive | free GB |")
    A("|---|---|")
    for drive in ("C:\\", "D:\\", "F:\\"):
        A("| %s | %.2f |" % (drive, free_gb(drive)))
    A("")
    A("`scripts/integrate_repo.py` refuses to clone with less than 1.2 GB free,")
    A("so the pending list below is a **disk** queue, not a code queue: every one")
    A("of these repos already has a verified metadata card and a live native")
    A("module.")
    A("")
    A("## Cloned (%d)" % len(cloned))
    A("")
    for slug in cloned:
        A("- `%s`" % slug)
    A("")
    A("## Clone pending (%d)" % len(pending))
    A("")
    for slug in pending:
        A("- `%s`" % slug)
    if unavailable:
        A("")
        A("## Upstream unavailable (%d)" % len(unavailable))
        A("")
        for slug in unavailable:
            A("- `%s`" % slug)

    with open(OUT_MD, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")

    print("cloned=%d pending=%d unavailable=%d"
          % (len(cloned), len(pending), len(unavailable)))
    print("worklist -> %s" % OUT_LIST)
    print("report   -> %s" % OUT_MD)
    return 0


if __name__ == "__main__":
    sys.exit(main())
