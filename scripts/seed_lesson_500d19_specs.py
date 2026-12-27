"""Seed the empire manifest with Hassan's list #500d19 (500 rows) — merge-safe.

Only rows owned by this batch are appended (other canonical slugs belong to other
sessions' batches and are left untouched).  Rules: anchor rows never change,
existing rows are never rewritten, new rows keep canonical order, licence truth
comes from `empire_lesson_500d19_licenses.json`, unresolved stays unverified.

    python scripts/seed_lesson_500d19_specs.py --dry-run
    python scripts/seed_lesson_500d19_specs.py [--refresh]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import lesson_500d19_specs as curated  # noqa: E402
from brain import user_batch_500d19 as ub  # noqa: E402

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
BAK_FILE = ROOT / "brain" / "data" / "empire_specs.bak.json"
LICENSE_FILE = ROOT / "brain" / "data" / "empire_lesson_500d19_licenses.json"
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
    ap.add_argument("--refresh", action="store_true")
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
    pos = {s.lower(): i for i, s in enumerate(order)}
    have = {str(r.get("slug", "")).lower(): r for r in manifest}
    lic = _licenses()
    by_slug = ub.by_slug()
    next_num = max([int(r.get("num", 0)) for r in manifest] or [0]) + 1
    added = 0
    new_rows = []
    for row in ub.repo_rows():
        key = row["slug_lower"]
        if key in have:
            continue
        spec = curated.SPECS.get(row["num"])
        if not spec:
            continue
        licrow = lic.get(key, {})
        license_id = licrow.get("license", "unverified")
        if license_id in ("NOT-FOUND", "RATE-LIMITED", ""):
            license_id = "unverified"
        new_rows.append({
            "slug": row["slug"], "name": row["name"], "license": license_id,
            "domain": spec[0], "summary": spec[1],
            "extra_ops": list(curated.EXTRA_OPS.get(row["num"], ())),
            "license_verified": bool(licrow.get("verified", False)),
            "license_detail": licrow.get("detail", ""),
            "link_status": licrow.get("link_status", "unchecked"),
            "user_num": row["num"], "list_id": ub.LIST_ID,
            "source": row["source"], "flag": row["flag"],
        })
    new_rows.sort(key=lambda r: pos.get(str(r["slug"]).lower(), 10 ** 9))
    for r in new_rows:
        r["num"] = next_num
        next_num += 1
        added += 1

    rows = list(manifest) + new_rows
    if args.refresh:
        refreshed = 0
        for row in rows:
            if str(row.get("list_id", "")) != ub.LIST_ID:
                continue
            spec = curated.SPECS.get(row.get("user_num"))
            if spec and (row.get("domain") != spec[0] or row.get("summary") != spec[1]):
                row["domain"], row["summary"] = spec[0], spec[1]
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
        print("refreshed %d owned rows" % refreshed)

    print("manifest rows: %d -> %d (added %d new 500d19 rows)" % (
        len(manifest), len(rows), added))
    if args.dry_run:
        return 0
    _atomic_write(SPECS_FILE, rows)
    print("wrote %s" % SPECS_FILE.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
