"""Seed the empire manifest with Hassan's seventh list (650 rows) — merge-safe.

Rules (identical to the #547 / #948 / #905 seeders):

* rows already in the manifest are never rewritten (another session may own them);
* the 550 anchor rows are asserted untouched;
* new rows are appended in `programme_canon.canonical_slugs()` order, so the
  manifest and the canon tell the same story;
* licence truth comes from `brain/data/empire_lesson_650_licenses.json`;
  an unresolved repo is seeded `unverified`, never guessed;
* rows that name no repo (flag `x`) are not seeded.

    python scripts/seed_lesson_650_specs.py --dry-run
    python scripts/seed_lesson_650_specs.py
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import lesson_650_specs as curated  # noqa: E402
from brain import user_batch_650 as ub  # noqa: E402

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
BAK_FILE = ROOT / "brain" / "data" / "empire_specs.bak.json"
LICENSE_FILE = ROOT / "brain" / "data" / "empire_lesson_650_licenses.json"
GH_FILE = ROOT / "brain" / "data" / "empire_lesson_650_github.json"
ANCHOR_COUNT = 550


def _load(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def _best_manifest() -> list:
    """The live manifest wins; the backup is only a torn-write rescue.

    (Preferring "whichever file is bigger" once propagated a stale backup over a
    freshly refreshed live file — the live file is the newer truth.)
    """
    live = _load(SPECS_FILE, [])
    if isinstance(live, list) and len(live) >= ANCHOR_COUNT:
        return live
    backup = _load(BAK_FILE, [])
    if isinstance(backup, list) and len(backup) > len(live or []):
        return backup
    return live if isinstance(live, list) else []


def _atomic_write(path: Path, rows: list) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def _licenses() -> dict:
    rows = _load(LICENSE_FILE, [])
    if not isinstance(rows, list):
        return {}
    return {str(r.get("slug", "")).lower(): r for r in rows if isinstance(r, dict)}


def _github() -> dict:
    data = _load(GH_FILE, {})
    return {str(k).lower(): v for k, v in data.items()} if isinstance(data, dict) else {}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--allow-missing", action="store_true",
                    help="seed unresolved rows as unverified instead of refusing")
    ap.add_argument("--refresh", action="store_true",
                    help="rewrite domain/summary/licence of rows this batch owns (list_id 650)")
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
    gh = _github()
    by_slug = ub.by_slug()
    next_num = len(manifest) + 1
    added = 0
    missing_curation = []
    other_batch = 0

    def _bundle(key: str, row: dict, spec: tuple) -> dict:
        licrow = lic.get(key, {})
        ghrow = gh.get(key, {})
        license_id = licrow.get("license", "unverified")
        if license_id in ("NOT-FOUND", "RATE-LIMITED", ""):
            license_id = "unverified"
        link_status = licrow.get("link_status", "unchecked")
        if ghrow.get("status") == 200 and ghrow.get("archived"):
            link_status = "archived"
        return {
            "slug": row["slug"],
            "name": row["name"],
            "license": license_id,
            "domain": spec[0],
            "summary": spec[1],
            "extra_ops": list(curated.EXTRA_OPS.get(row["num"], ())),
            "license_verified": bool(licrow.get("verified", False)),
            "license_detail": licrow.get("detail", ""),
            "link_status": link_status,
            "user_num": row["num"],
            "list_id": ub.LIST_ID,
            "source": row["source"],
            "flag": row["flag"],
            "num": 0,
            "github_full_name": ghrow.get("full_name", ""),
            "github_stars": ghrow.get("stars", 0),
            "github_language": ghrow.get("language", ""),
            "size_kb": ghrow.get("size_kb", 0),
        }

    for slug in order:
        key = slug.lower()
        if key in have:
            continue
        row = by_slug.get(key)
        if row is None:
            # another session's approved batch (650b, 905, ...) — their seeder
            # owns that row, this batch must not invent a spec for it
            other_batch += 1
            continue
        spec = curated.SPECS.get(row["num"])
        if spec is None:
            missing_curation.append(slug)
            continue
        entry = _bundle(key, row, spec)
        entry["num"] = next_num
        have[key] = entry
        next_num += 1
        added += 1

    rows = [have[s.lower()] for s in order if s.lower() in have]
    # `num` is derived from the canon order, never from a wall clock or a write
    # order: two sessions write this manifest, so a gap would be a lie.
    renumbered = 0
    for position, row in enumerate(rows, 1):
        if row.get("num") != position:
            row["num"] = position
            renumbered += 1
    refreshed = 0
    if args.refresh:
        for row in rows:
            if str(row.get("list_id", "")) != ub.LIST_ID:
                continue
            spec = curated.SPECS.get(row.get("user_num"))
            if not spec:
                continue
            if row.get("domain") != spec[0] or row.get("summary") != spec[1]:
                row["domain"] = spec[0]
                row["summary"] = spec[1]
                row["extra_ops"] = list(curated.EXTRA_OPS.get(row.get("user_num"), ()))
                refreshed += 1
            key = str(row.get("slug", "")).lower()
            licrow = lic.get(key, {})
            license_id = licrow.get("license", "unverified")
            if license_id in ("NOT-FOUND", "RATE-LIMITED", ""):
                license_id = "unverified"
            ghrow = gh.get(key, {})
            for k, value in (("license", license_id),
                             ("license_verified", bool(licrow.get("verified", False))),
                             ("license_detail", licrow.get("detail", "")),
                             ("link_status", licrow.get("link_status", "unchecked")),
                             ("github_full_name", ghrow.get("full_name", "")),
                             ("github_stars", ghrow.get("stars", 0)),
                             ("github_language", ghrow.get("language", "")),
                             ("size_kb", ghrow.get("size_kb", 0))):
                if row.get(k) != value:
                    row[k] = value
                    refreshed += 1
    if missing_curation and not args.allow_missing:
        print("NOT SEEDED (no curated spec): %d" % len(missing_curation))
        for slug in missing_curation[:20]:
            print("  " + slug)
        return 4
    expected = [s.lower() for s in order if s.lower() in have]
    if [str(r.get("slug", "")).lower() for r in rows] != expected:
        print("ORDER MISMATCH after merge — refusing to write")
        return 5
    print("manifest rows: %d -> %d (added %d, skipped %d without spec, %d owned by other batches)" % (
        len(manifest), len(rows), added, len(missing_curation), other_batch))
    print("renumbered %d rows to the canon order" % renumbered)
    if args.refresh:
        print("refreshed %d owned rows from curated specs" % refreshed)
    if args.dry_run:
        return 0
    _atomic_write(SPECS_FILE, rows)
    print("wrote %s" % SPECS_FILE.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
