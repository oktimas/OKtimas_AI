#!/usr/bin/env python3
"""Seed the empire manifest with Hassan's tenth list (650e) — merge-safe.

Rules (identical to the #547 / #948 / #650 / #650b / #650c / #650d seeders):

* rows already in the manifest are never rewritten (another session may own them);
* the 550 anchor rows are asserted untouched;
* new rows are appended in `programme_canon.canonical_slugs()` order, so the
  manifest and the canon tell the same story;
* licence truth comes from the GitHub check / alias evidence already recorded in
  `brain/data/empire_batch_650e_*.json`; an unresolved repo is `unverified`,
  never guessed;
* rows that name no verified repo are not seeded — they stay reported as `none`.

    python scripts/seed_lesson_650e_specs.py --dry-run
    python scripts/seed_lesson_650e_specs.py
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import lesson_650e_specs as curated  # noqa: E402
from brain import user_batch_650e as ub  # noqa: E402

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
BAK_FILE = ROOT / "brain" / "data" / "empire_specs.bak.json"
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


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--refresh", action="store_true",
                    help="rewrite domain/summary/licence of rows this batch owns (list_id 650e)")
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
    by_slug = ub.by_slug()
    next_num = len(manifest) + 1
    added = 0
    missing_curation = []
    other_batch = 0

    for slug in order:
        key = slug.lower()
        if key in have:
            continue
        row = by_slug.get(key)
        if row is None:
            other_batch += 1
            continue
        spec = curated.SPECS.get(row["num"])
        if spec is None:
            missing_curation.append(slug)
            continue
        res = ub.resolution(row["num"])
        license_id = res.get("license") or "unverified"
        if license_id in ("NOT-FOUND", "RATE-LIMITED", "NOASSERTION", ""):
            license_id = "unverified" if license_id != "NOASSERTION" else "NOASSERTION"
        entry = {
            "slug": row["slug"],
            "name": row["listed"],
            "license": license_id,
            "domain": spec[0],
            "summary": spec[1],
            "extra_ops": list(curated.EXTRA_OPS.get(row["num"], ())),
            "license_verified": license_id not in ("unverified",),
            "license_detail": "GitHub license API" if license_id not in ("unverified",) else
                              "no SPDX id returned by GitHub",
            "link_status": "archived" if res.get("archived") else "ok",
            "user_num": row["num"],
            "list_id": ub.LIST_ID,
            "source": "user_list_650e",
            "flag": row.get("flag", ""),
            "num": 0,
            "github_full_name": row["slug"],
            "github_stars": res.get("stars", 0),
            "github_language": res.get("language", ""),
            "size_kb": res.get("size_kb", 0),
        }
        have[key] = entry
        next_num += 1
        added += 1

    rows = [have[s.lower()] for s in order if s.lower() in have]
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

    if missing_curation:
        print("NOT SEEDED (no curated spec): %d" % len(missing_curation))
        for slug in missing_curation[:20]:
            print("  " + slug)
        return 4
    expected = [s.lower() for s in order if s.lower() in have]
    if [str(r.get("slug", "")).lower() for r in rows] != expected:
        print("ORDER MISMATCH after merge — refusing to write")
        return 5

    print("manifest rows: %d -> %d (added %d, %d owned by other batches)" % (
        len(manifest), len(rows), added, other_batch))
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
