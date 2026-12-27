"""Seed the manifest with the curated #221-#860 batch (wave by wave) — merge-safe.

Facts that shape this script:

* several sessions share this workspace, so the manifest can be rewritten by
  another writer at any moment.  This seeder therefore **merges**: rows that
  belong to other approved batches are preserved verbatim, never dropped;
* the 550 anchor rows are never touched (asserted against
  `programme_canon_550.SLUGS`);
* the final row order must equal `programme_canon.canonical_slugs()` so the
  programme gate and the manifest tell the same story;
* licence truth comes from `brain/data/empire_batch_221_860_licenses.json`;
  a slug with no resolved licence is seeded as `unverified`, never guessed.

Run:
    python scripts/seed_batch_221_860_specs.py --dry-run
    python scripts/seed_batch_221_860_specs.py
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import batch_221_860_specs as specs  # noqa: E402

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
BAK_FILE = ROOT / "brain" / "data" / "empire_specs.bak.json"
LICENSE_FILE = ROOT / "brain" / "data" / "empire_batch_221_860_licenses.json"
ANCHOR_COUNT = 550


def _load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def _atomic_write(path: Path, rows: list) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def _license_lookup() -> dict:
    rows = _load_json(LICENSE_FILE, [])
    if not isinstance(rows, list):
        return {}
    return {str(r.get("slug", "")).lower(): r for r in rows if isinstance(r, dict)}


def _best_manifest() -> list:
    """Live file and backup can disagree (concurrent writers); take the longer."""
    best: list = []
    for path in (SPECS_FILE, BAK_FILE):
        rows = _load_json(path, [])
        if isinstance(rows, list) and len(rows) > len(best):
            best = rows
    return best


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    from brain.programme_canon import canonical_slugs
    from brain.programme_canon_550 import SLUGS as ANCHOR_SLUGS

    manifest = _best_manifest()
    if len(manifest) < ANCHOR_COUNT:
        print("manifest missing or too short (%d rows)" % len(manifest))
        return 2

    anchor_rows = manifest[:ANCHOR_COUNT]
    got = [str(r.get("slug", "")).lower() for r in anchor_rows]
    want = [s.lower() for s in ANCHOR_SLUGS]
    if got != want:
        print("ANCHOR MISMATCH — refusing to write (rows 1..550 differ from canon)")
        for index, (a, b) in enumerate(zip(got, want)):
            if a != b:
                print("  row %d: manifest=%s canon=%s" % (index + 1, a, b))
                break
        return 3

    curated = {row["slug"].lower(): row for row in specs.batch_rows(_license_lookup())}
    existing = {}
    for row in manifest[ANCHOR_COUNT:]:
        slug = str(row.get("slug", "")).lower()
        if slug and slug not in existing:
            existing[slug] = row

    order = [s for s in canonical_slugs()[ANCHOR_COUNT:]]
    rows = [dict(r) for r in anchor_rows]
    added = preserved = 0
    missing: list = []
    for slug in order:
        key = slug.lower()
        if key in curated:
            rows.append(dict(curated[key]))
            added += 1
        elif key in existing:
            rows.append(dict(existing[key]))          # another session's row: keep as is
            preserved += 1
        else:
            missing.append(slug)

    for index, row in enumerate(rows[ANCHOR_COUNT:], 1):
        row["num"] = ANCHOR_COUNT + index
        row.setdefault("link_status", "unchecked")
        row.setdefault("license_detail", "")

    verified = sum(1 for r in rows[ANCHOR_COUNT:] if r.get("license_verified"))
    print("anchor=%d curated=%d preserved(other batches)=%d total=%d"
          % (ANCHOR_COUNT, added, preserved, len(rows)))
    print("licence-verified extensions: %d/%d" % (verified, len(rows) - ANCHOR_COUNT))
    if missing:
        print("WARNING: %d canon slug(s) have neither a curated spec nor an existing "
              "row and are not written: %s" % (len(missing), ", ".join(missing[:8])))
    if len(rows) != ANCHOR_COUNT + len(order):
        print("REFUSING TO WRITE: %d rows != %d expected" % (len(rows), ANCHOR_COUNT + len(order)))
        return 4

    if args.dry_run:
        print("dry run — nothing written")
        return 0

    _atomic_write(BAK_FILE, rows)
    _atomic_write(SPECS_FILE, rows)
    print("written:", SPECS_FILE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())