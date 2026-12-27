"""Normalise `empire_specs.json` to canonical order (idempotent, race-aware).

Several sessions share this workspace and append rows to the manifest.  The
invariant every batch test relies on is: manifest order ==
`programme_canon.canonical_slugs()` order, with anchor rows untouched.  This
script restores that invariant without dropping rows:

* loads the larger of the live manifest and its backup;
* refuses to write if the 550-anchor prefix does not match;
* canonical rows are written in canon order, any parked/extra rows keep their
  relative order after them;
* atomic replace, so a crash cannot leave a torn file.

    python scripts/reorder_specs_to_canon.py --dry-run
    python scripts/reorder_specs_to_canon.py
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
BAK_FILE = SPECS_FILE.with_name("empire_specs.bak.json")
ANCHOR_COUNT = 550


def _load(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    from brain.programme_canon import canonical_slugs
    from brain.programme_canon_550 import SLUGS as ANCHOR

    best = []
    for path in (SPECS_FILE, BAK_FILE):
        rows = _load(path)
        if isinstance(rows, list) and len(rows) > len(best):
            best = rows
    if len(best) < ANCHOR_COUNT:
        print("manifest too short (%d rows) — refusing" % len(best))
        return 2
    got = [str(r.get("slug", "")).lower() for r in best[:ANCHOR_COUNT]]
    if got != [s.lower() for s in ANCHOR]:
        print("ANCHOR MISMATCH — refusing")
        return 3

    order = canonical_slugs()
    try:  # stale slugs (dead 404 / old-owner aliases) are never seeded
        from brain.programme_canon_aliases import filter_canon
        order = filter_canon(order)
    except Exception:
        pass
    index = {s.lower(): i for i, s in enumerate(order)}
    canonical = [r for r in best if str(r.get("slug", "")).lower() in index]
    extras = [r for r in best if str(r.get("slug", "")).lower() not in index]
    canonical.sort(key=lambda r: index[str(r.get("slug", "")).lower()])
    rows = canonical + extras

    changed = [str(r.get("slug", "")).lower() for r in rows] != \
              [str(r.get("slug", "")).lower() for r in best]
    print("rows %d (%d canonical, %d extra) · order %s" % (
        len(rows), len(canonical), len(extras), "changed" if changed else "already canonical"))
    if args.dry_run or not changed:
        return 0
    tmp = SPECS_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, SPECS_FILE)
    print("wrote %s" % SPECS_FILE.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
