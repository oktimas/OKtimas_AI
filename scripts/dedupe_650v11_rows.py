#!/usr/bin/env python3
"""Remove duplicate manifest rows owned by batch 650v11 (one slug = one row).

Rows 1 and 2 of the list alias to the same upstream (`langchain-ai/langgraph`),
so the append seeder created two manifest rows for one repo.  This script keeps
the first row in canon order, drops later duplicates of the same slug that this
batch owns, renumbers the whole manifest gap-free, and writes atomically after a
timestamped backup.

    python scripts/dedupe_650v11_rows.py --dry-run
    python scripts/dedupe_650v11_rows.py
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
BACKUP_DIR = ROOT / "brain" / "data" / "backups"
LIST_ID = "650v11"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    rows = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    seen: set[str] = set()
    out: list = []
    dropped: list = []
    for row in rows:
        if str(row.get("list_id", "")) == LIST_ID:
            key = str(row.get("slug", "")).lower()
            if key in seen:
                dropped.append(row)
                continue
            seen.add(key)
        out.append(row)
    for position, row in enumerate(out, 1):
        row["num"] = position
    print("rows %d -> %d · dropped duplicates %d" % (len(rows), len(out), len(dropped)))
    for row in dropped:
        print("  drop", row.get("slug"), row.get("user_num"))
    if args.dry_run or not dropped:
        print("nothing written" if not dropped else "dry-run")
        return 0
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = BACKUP_DIR / ("empire_specs.before_650v11_dedupe_%s.json" % stamp)
    shutil.copy2(SPECS_FILE, backup)
    tmp = SPECS_FILE.with_suffix(SPECS_FILE.suffix + ".tmp")
    tmp.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, SPECS_FILE)
    check = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    print("written rows=%d gap_free=%s backup=%s" % (
        len(check), [r.get("num") for r in check] == list(range(1, len(check) + 1)),
        backup.name))
    return 0


if __name__ == "__main__":
    sys.exit(main())
