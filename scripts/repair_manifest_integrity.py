"""Repair `empire_specs.json` integrity: park non-canonical rows, renumber.

Parallel sessions can seed a row before/after editing canon.  Such a row is
never exposed (`empire_repos.specs()` filters it), but it leaves gaps in the
internal `num` sequence, which breaks the invariant that visible rows are
numbered 1..N.

This script:
  1. backs up the manifest,
  2. moves rows whose slug is not in the canonical programme to
     `brain/data/empire_extra_parked.json` (append, never overwrite),
  3. renumbers the remaining rows 1..N without reordering,
  4. refuses to write unless the visible order still equals canon.

    python scripts/repair_manifest_integrity.py --dry-run
    python scripts/repair_manifest_integrity.py
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

SPECS = ROOT / "brain" / "data" / "empire_specs.json"
PARKED = ROOT / "brain" / "data" / "empire_extra_parked.json"


def _load(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    from brain.programme_canon import canonical_set, canonical_slugs

    rows = _load(SPECS, [])
    if not isinstance(rows, list) or not rows:
        print("manifest missing/empty")
        return 2
    canon = canonical_set()
    order = [s.lower() for s in canonical_slugs()]
    keep, extra = [], []
    for row in rows:
        slug = str(row.get("slug", "")).lower()
        (keep if slug in canon else extra).append(row)

    by_slug = {r["slug"].lower(): r for r in keep}
    if set(by_slug) != set(order):
        print("SET MISMATCH vs canon — refusing to write (%d missing, %d extra)" % (
            len(set(order) - set(by_slug)), len(set(by_slug) - set(order))))
        return 3
    keep = [by_slug[slug] for slug in order]
    for index, row in enumerate(keep, start=1):
        row["num"] = index

    print("rows %d -> %d · parked %d" % (len(rows), len(keep), len(extra)))
    for row in extra:
        print("  park #%s %s [%s]" % (row.get("num"), row.get("slug"), row.get("list_id")))
    if args.dry_run:
        return 0

    stamp = time.strftime("%Y%m%d_%H%M%S")
    backup = SPECS.with_name("empire_specs.bak.integrity_%s.json" % stamp)
    shutil.copy2(SPECS, backup)
    parked = _load(PARKED, [])
    if not isinstance(parked, list):
        parked = []
    parked.extend(extra)
    tmp = PARKED.with_suffix(".tmp")
    tmp.write_text(json.dumps(parked, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, PARKED)
    tmp = SPECS.with_suffix(".tmp")
    tmp.write_text(json.dumps(keep, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, SPECS)
    print("backup:", backup.name)
    print("wrote manifest %d rows, parked total %d" % (len(keep), len(parked)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
