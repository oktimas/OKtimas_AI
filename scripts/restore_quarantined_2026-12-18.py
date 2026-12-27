# -*- coding: utf-8 -*-
"""Undo `scripts/quarantine_dead_modules.py` for 2026-12-18 (generated).

    python scripts/restore_quarantined_2026-12-18.py            # restore everything
    python scripts/restore_quarantined_2026-12-18.py --dry-run
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "brain" / "data" / "quarantine_2026-12-18.json"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    restored = missing = 0
    for row in data["moved"]:
        src = ROOT / row["quarantine_path"]
        dst = ROOT / row["original_path"]
        if not src.is_file():
            missing += 1
            continue
        print("%s -> %s" % (row["quarantine_path"], row["original_path"]))
        if not args.dry_run:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dst))
        restored += 1
    print("restored %d, missing %d" % (restored, missing))
    return 0


if __name__ == "__main__":
    sys.exit(main())
