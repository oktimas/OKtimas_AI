# -*- coding: utf-8 -*-
"""Make sure every repo of the 2026-12-09 batch gets its own bridge.

`scripts/repo_strict_audit.py` accepts a repo when a generic brain module name
carries its slug, so some batch rows never get a dedicated bridge. This script
adds every batch row that has no dedicated brain/<slug>_integration.py to
docs/repo_truth_missing.json (union with the strict-missing rows) so that
`scripts/build_repo_wave_truth.py` generates one bridge per batch repo.

Usage: python -B scripts/prepare_repo_batch500_truth.py [--dry-run]
"""
from __future__ import annotations

import json
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(BASE, "docs")
BRAIN = os.path.join(BASE, "brain")
QUEUE = os.path.join(DOCS, "oktimas_repo_queue.json")
MISSING = os.path.join(DOCS, "repo_truth_missing.json")
SOURCE_TAG = os.environ.get("OKTIMAS_BATCH_TAG", "batch_user_500_2026-12-09")


def slugify(text):
    s = re.sub(r"[^a-z0-9]+", "_", (text or "").lower()).strip("_")
    s = re.sub(r"_+", "_", s)
    if not s or s[0].isdigit():
        s = "r_" + s
    return s


def has_bridge(row):
    repo = (row.get("repo") or "").strip()
    last = repo.split("/")[-1]
    for cand in (slugify(row.get("name") or ""), slugify(last)):
        if cand and os.path.exists(os.path.join(BRAIN, cand + "_integration.py")):
            text = open(os.path.join(BRAIN, cand + "_integration.py"),
                        encoding="utf-8", errors="replace").read()
            if repo.lower() in text.lower():
                return True
    return False


def main():
    dry = "--dry-run" in sys.argv
    queue = json.load(open(QUEUE, encoding="utf-8"))
    batch = [e for e in queue
             if any(SOURCE_TAG in (s.get("source") or "") for s in (e.get("sources") or []))]
    print("batch rows: %d" % len(batch))

    strict = json.load(open(MISSING, encoding="utf-8")) if os.path.exists(MISSING) else []
    seen = {(r.get("repo") or "").strip().lower() for r in strict}
    print("strict missing: %d" % len(strict))

    need, have = 0, 0
    for e in batch:
        if has_bridge(e):
            have += 1
            continue
        key = (e.get("repo") or "").strip().lower()
        if key in seen:
            continue
        strict.append({
            "queue_id": e.get("queue_id"),
            "name": e.get("name"),
            "repo": e.get("repo"),
            "raw_repo": e.get("repo"),
            "status": e.get("status"),
            "license": e.get("license"),
            "desc": ((e.get("sources") or [{}])[0].get("purpose") or ""),
        })
        seen.add(key)
        need += 1
    print("batch rows with dedicated bridge: %d | added to truth list: %d | list now: %d"
          % (have, need, len(strict)))

    if dry:
        print("dry run, nothing written")
        return 0
    with open(MISSING, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(strict, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    print("wrote docs/repo_truth_missing.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
