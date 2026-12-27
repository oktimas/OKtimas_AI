"""Seed the empire manifest with Hassan's sixth list (650 rows) — merge-safe.

Rules identical to the #948 / #547 seeders: existing rows are never rewritten,
the 550 anchor is asserted, new rows follow canonical order, licence truth comes
from evidence (`empire_lesson_650b_licenses.json`), unresolved stays unverified.

    python scripts/seed_lesson_650b_specs.py --dry-run
    python scripts/seed_lesson_650b_specs.py [--refresh]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import lesson_650b_specs as curated  # noqa: E402
from brain import user_batch_650b as ub  # noqa: E402

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
BAK_FILE = ROOT / "brain" / "data" / "empire_specs.bak.json"
LICENSE_FILE = ROOT / "brain" / "data" / "empire_lesson_650b_licenses.json"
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
    ap.add_argument("--allow-missing", action="store_true")
    ap.add_argument("--refresh", action="store_true",
                    help="refresh domain/summary/licence of rows this batch owns")
    args = ap.parse_args()

    from brain.programme_canon import canonical_slugs
    from brain.programme_canon_550 import SLUGS as ANCHOR

    manifest = _best_manifest()
    if len(manifest) < ANCHOR_COUNT:
        print("manifest missing or too short (%d rows)" % len(manifest))
        return 2
    if [str(r.get("slug", "")).lower() for r in manifest[:ANCHOR_COUNT]] != \
            [s.lower() for s in ANCHOR]:
        print("ANCHOR MISMATCH — refusing to write")
        return 3

    order = canonical_slugs()
    have = {str(r.get("slug", "")).lower(): r for r in manifest}
    lic = _licenses()
    by_slug = ub.by_slug()
    next_num = len(manifest) + 1
    added = 0
    missing_curation = []
    for slug in order:
        key = slug.lower()
        if key in have:
            continue
        row = by_slug.get(key)
        spec = curated.SPECS.get(row["num"]) if row else None
        if row is None or spec is None:
            missing_curation.append(slug)
            continue
        licrow = lic.get(key, {})
        license_id = licrow.get("license", "unverified")
        if license_id in ("NOT-FOUND", "RATE-LIMITED", ""):
            license_id = "unverified"
        have[key] = {
            "slug": row["slug"], "name": row["name"], "license": license_id,
            "domain": spec[0], "summary": spec[1],
            "extra_ops": list(curated.EXTRA_OPS.get(row["num"], ())),
            "license_verified": bool(licrow.get("verified", False)),
            "license_detail": licrow.get("detail", ""),
            "link_status": licrow.get("link_status", "unchecked"),
            "user_num": row["num"], "list_id": ub.LIST_ID,
            "source": row["source"], "flag": row["flag"], "num": next_num,
        }
        next_num += 1
        added += 1

    rows = [have[s.lower()] for s in order if s.lower() in have]
    refreshed = 0
    if args.refresh:
        for row in rows:
            if str(row.get("list_id", "")) != ub.LIST_ID:
                continue
            spec = curated.SPECS.get(row.get("user_num"))
            if not spec:
                continue
            if row.get("domain") != spec[0] or row.get("summary") != spec[1]:
                row["domain"], row["summary"] = spec[0], spec[1]
                row["extra_ops"] = list(curated.EXTRA_OPS.get(row.get("user_num"), ()))
                refreshed += 1
            licrow = lic.get(str(row.get("slug", "")).lower(), {})
            license_id = licrow.get("license", "unverified")
            if license_id in ("NOT-FOUND", "RATE-LIMITED", ""):
                license_id = "unverified"
            for key, value in (("license", license_id),
                               ("license_verified", bool(licrow.get("verified", False))),
                               ("license_detail", licrow.get("detail", "")),
                               ("link_status", licrow.get("link_status", "unchecked"))):
                if row.get(key) != value:
                    row[key] = value
                    refreshed += 1

    if missing_curation and not args.allow_missing:
        print("NOT SEEDED (no curated spec): %d" % len(missing_curation))
        for slug in missing_curation[:20]:
            print("  " + slug)
        return 4
    if [str(r.get("slug", "")).lower() for r in rows] != [s.lower() for s in order]:
        print("ORDER MISMATCH after merge — refusing to write")
        return 5
    print("manifest rows: %d -> %d (added %d, skipped %d)" % (
        len(manifest), len(rows), added, len(missing_curation)))
    if args.refresh:
        print("refreshed %d owned rows" % refreshed)
    if args.dry_run:
        return 0
    _atomic_write(SPECS_FILE, rows)
    print("wrote %s" % SPECS_FILE.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
