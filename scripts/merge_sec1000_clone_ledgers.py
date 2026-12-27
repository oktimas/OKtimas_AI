#!/usr/bin/env python3
"""Merge the sec1000 shard ledgers into the main clone ledger.

Sharded workers write `brain/data/empire_batch_sec1000_clones_shard{N}.json`
(separate files, so no two writers touch the same JSON).  This merges them into
`brain/data/empire_batch_sec1000_clones.json`, preferring a successful state
(cloned/snapshot) over deferred/failed and the newest timestamp otherwise.

Run: python scripts/merge_sec1000_clone_ledgers.py
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "brain" / "data"
MAIN = DATA / "empire_batch_sec1000_clones.json"


def load(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8")).get("rows", {})
    except Exception:
        return {}


def rank(row: dict) -> int:
    state = row.get("state")
    if state in ("cloned", "snapshot"):
        return 3
    if state == "failed":
        return 2
    if state == "deferred":
        return 1
    return 0


def main() -> int:
    merged = load(MAIN)
    sources = sorted(DATA.glob("empire_batch_sec1000_clones_shard*.json"))
    print("main rows: %d · shard files: %d" % (len(merged), len(sources)))
    for path in sources:
        rows = load(path)
        changed = 0
        for num, row in rows.items():
            old = merged.get(num, {})
            if rank(row) > rank(old) or (
                    rank(row) == rank(old)
                    and str(row.get("at", "")) >= str(old.get("at", ""))):
                merged[num] = row
                changed += 1
        print("  %-50s rows=%d changed=%d" % (path.name, len(rows), changed))
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "policy": "sharded on-disk snapshots merged; state order cloned/snapshot > failed > deferred",
        "rows": merged,
    }
    tmp = MAIN.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, indent=1, ensure_ascii=False, sort_keys=True),
                   encoding="utf-8")
    tmp.replace(MAIN)
    counts = {}
    for r in merged.values():
        counts[r.get("state")] = counts.get(r.get("state"), 0) + 1
    print("merged rows: %d · states: %s" % (len(merged), counts))
    return 0


if __name__ == "__main__":
    sys.exit(main())
