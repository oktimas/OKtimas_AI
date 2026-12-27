# -*- coding: utf-8 -*-
"""Add the user's 1000-row repo table to the OKTIMAS master queue.

Reads docs/repo_queue_parts/batch_user_1000_2026-12-08.csv (row number, name,
URL, purpose, category) and appends only repos that are not already in
docs/oktimas_repo_queue.json (dedupe on lower-cased owner/repo).

Usage: python -B scripts/add_repo_batch_1000.py [--dry-run]
"""
from __future__ import annotations

import datetime
import json
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QPATH = os.path.join(BASE, "docs", "oktimas_repo_queue.json")
BATCH = os.path.join(BASE, "docs", "repo_queue_parts", "batch_user_1000_2026-12-08.csv")
SOURCE = "docs/repo_queue_parts/batch_user_1000_2026-12-08"

LINE = re.compile(
    r"^\s*(\d+)\s*,\s*(.+?)\s*,\s*(https://github\.com/[^\s,]+)\s*,\s*(.*?)\s*,\s*(.*?)\s*$"
)


def split_url(url: str):
    u = re.sub(r"^https?://github\.com/", "", url.strip().rstrip("/"), flags=re.I)
    parts = [p for p in u.split("/") if p]
    return parts


def main() -> int:
    dry = "--dry-run" in sys.argv
    if not os.path.exists(BATCH):
        print("missing batch file:", BATCH)
        return 1

    rows, unparsed = [], []
    with open(BATCH, encoding="utf-8") as fh:
        for raw in fh:
            raw = raw.rstrip("\r\n")
            if not raw.strip() or raw.lstrip().startswith("#"):
                continue
            m = LINE.match(raw)
            if not m:
                unparsed.append(raw[:120])
                continue
            num, name, url, purpose, cat = m.groups()
            rows.append((int(num), name.strip(), url.strip(), purpose.strip(), cat.strip()))

    print("csv rows parsed: %d  unparsed: %d" % (len(rows), len(unparsed)))
    for u in unparsed[:10]:
        print("  UNPARSED:", u)

    with open(QPATH, encoding="utf-8") as fh:
        queue = json.load(fh)

    known = set()
    for e in queue:
        for k in (e.get("key"), e.get("repo")):
            if k:
                known.add(k.strip().lower().strip("/"))

    next_id = max((e.get("queue_id") or 0) for e in queue) + 1
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    added, dup, bad = 0, 0, 0
    batch_seen = {}
    new_entries = []

    for num, name, url, purpose, cat in rows:
        parts = split_url(url)
        if len(parts) < 2:
            bad += 1
            print("  BAD URL:", url)
            continue
        repo = (parts[0] + "/" + parts[1]).lower()
        subpath = "/".join(parts[2:])
        if repo in batch_seen or repo in known:
            dup += 1
            continue
        batch_seen[repo] = num
        entry = {
            "queue_id": next_id,
            "name": name or parts[1],
            "repo": repo,
            "url": "https://github.com/%s/%s" % (parts[0], parts[1]),
            "key": repo,
            "sources": [{
                "source": SOURCE,
                "order": num,
                "original_number": str(num),
                "purpose": purpose,
                "category": cat,
                "note": "user batch 2026-12-08" + (" subpath " + subpath if subpath else ""),
            }],
            "status": "PENDING",
            "license": None,
            "upstream_code_vendored": False,
            "note": "",
            "added_ts": now,
        }
        new_entries.append(entry)
        next_id += 1
        added += 1

    print("unique in batch: %d  already in queue: %d  bad: %d  new: %d"
          % (len(batch_seen), dup, bad, added))
    if dry:
        print("dry run only, queue untouched")
        return 0

    queue.extend(new_entries)
    tmp = QPATH + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(queue, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    os.replace(tmp, QPATH)
    print("queue entries now: %d" % len(queue))
    print("wrote %s" % os.path.relpath(QPATH, BASE))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
