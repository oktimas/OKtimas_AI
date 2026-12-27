"""Renumber `empire_specs.json` contiguously (1..N in file order), atomically.

Concurrent seeding can leave holes: a batch seeder appends rows with
`num = len(manifest)+1`, then drops rows that lost canon status, leaving gaps.
Numbers are internal identifiers, so normalising them keeps every consumer
(seeders, tests, reports) on the documented `1..N` invariant.

    python scripts/renumber_specs.py --dry-run
    python scripts/renumber_specs.py
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
BAK_FILE = SPECS_FILE.with_name("empire_specs.bak.json")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    best = []
    for path in (SPECS_FILE, BAK_FILE):
        try:
            rows = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if isinstance(rows, list) and len(rows) > len(best):
            best = rows
    if not best:
        print("manifest unreadable")
        return 2
    changed = 0
    for index, row in enumerate(best, start=1):
        if int(row.get("num", 0)) != index:
            row["num"] = index
            changed += 1
    print("rows %d · renumbered %d" % (len(best), changed))
    if args.dry_run or not changed:
        return 0
    tmp = SPECS_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(best, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, SPECS_FILE)
    print("wrote %s" % SPECS_FILE.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
