"""Seed the empire manifest with Hassan's fourth list (547 repos) — merge-safe.

Rules (same as the #221-#860 seeder):

* rows already in the manifest are never rewritten (another session may own them);
* the 550 anchor rows are asserted untouched;
* new rows are appended in `programme_canon.canonical_slugs()` order, so the
  manifest and the canon tell the same story;
* licence truth comes from `brain/data/empire_lesson_547_licenses.json`;
  an unresolved repo is seeded `unverified`, never guessed.

    python scripts/seed_lesson_547_specs.py --dry-run
    python scripts/seed_lesson_547_specs.py
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import lesson_547_specs as curated  # noqa: E402
from brain import user_batch_547 as ub  # noqa: E402

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
BAK_FILE = ROOT / "brain" / "data" / "empire_specs.bak.json"
LICENSE_FILE = ROOT / "brain" / "data" / "empire_lesson_547_licenses.json"
ANCHOR_COUNT = 550


def _load(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def _best_manifest() -> list:
    best: list = []
    for path in (SPECS_FILE, BAK_FILE):
        rows = _load(path, [])
        if isinstance(rows, list) and len(rows) > len(best):
            best = rows
    return best


def _atomic_write(path: Path, rows: list) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def _licenses() -> dict:
    rows = _load(LICENSE_FILE, [])
    if not isinstance(rows, list):
        return {}
    return {str(r.get("slug", "")).lower(): r for r in rows if isinstance(r, dict)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    from brain.programme_canon import canonical_slugs
    from brain.programme_canon_550 import SLUGS as ANCHOR

    manifest = _best_manifest()
    if len(manifest) < ANCHOR_COUNT:
        print("manifest missing or too short (%d rows)" % len(manifest))
        return 2
    got = [str(r.get("slug", "")).lower() for r in manifest[:ANCHOR_COUNT]]
    if got != [s.lower() for s in ANCHOR]:
        print("ANCHOR MISMATCH — refusing to write")
        return 3

    order = canonical_slugs()
    have = {str(r.get("slug", "")).lower(): r for r in manifest}
    lic = _licenses()
    by_num = ub.by_num()
    next_num = len(manifest) + 1
    added = 0
    missing_curation = []
    for index, slug in enumerate(order):
        if slug.lower() in have:
            continue
        row = by_num.get(index + 1) if index < ub.EXPECTED_COUNT else None
        # find by slug regardless of position (overlaps shift numbering)
        if row is None or row["slug_lower"] != slug.lower():
            row = ub.by_slug().get(slug.lower())
        spec = curated.SPECS.get(row["num"]) if row else None
        if row is None or spec is None:
            missing_curation.append(slug)
            continue
        licrow = lic.get(slug.lower(), {})
        have[slug.lower()] = {
            "slug": row["slug"],
            "name": row["name"],
            "license": licrow.get("license", "unverified"),
            "domain": spec[0],
            "summary": spec[1],
            "extra_ops": [],
            "license_verified": bool(licrow.get("verified", False)),
            "license_detail": licrow.get("detail", ""),
            "link_status": licrow.get("link_status", "unchecked"),
            "user_num": row["num"],
            "list_id": ub.LIST_ID,
            "source": row["source"],
            "num": next_num,
        }
        next_num += 1
        added += 1

    rows = [have[s.lower()] for s in order if s.lower() in have]
    if missing_curation:
        print("NOT SEEDED (no curated spec): %d" % len(missing_curation))
        for slug in missing_curation[:20]:
            print("  " + slug)
        return 4
    if [str(r.get("slug", "")).lower() for r in rows] != [s.lower() for s in order]:
        print("ORDER MISMATCH after merge — refusing to write")
        return 5
    print("manifest rows: %d -> %d (added %d)" % (len(manifest), len(rows), added))
    if args.dry_run:
        return 0
    _atomic_write(SPECS_FILE, rows)
    print("wrote %s" % SPECS_FILE.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
