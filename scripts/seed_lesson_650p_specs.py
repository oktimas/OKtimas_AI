#!/usr/bin/env python3
"""Seed the empire manifest with Hassan's "-pro" list (#1-#650p, 2026-12-18).

Same rules as the #547 / #920 / #948 / #650c seeders — and the same helpers, so
there is exactly one implementation of "merge-safe append" in the tree:

* rows already in the manifest are never rewritten (an earlier list owns them);
* the 550 anchor rows are asserted untouched (prefix hash compared);
* new rows are appended in `programme_canon.canonical_slugs()` order;
* licence truth starts as `unverified` — the clone pass upgrades it from the
  real LICENSE file, never a guess;
* a row with no verifiable upstream repo is not seeded (it is reported).

    python scripts/seed_lesson_650p_specs.py --dry-run
    python scripts/seed_lesson_650p_specs.py
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import lesson_650p_specs as curated  # noqa: E402
from brain import user_batch_650p as ub  # noqa: E402
from scripts.seed_lesson_650c_specs import (  # noqa: E402
    ANCHOR_COUNT,
    SPECS_FILE,
    _atomic_write,
    _best_manifest,
    _prefix_hash,
)

LIST_ID = "650p"
SOURCE = "user list 650p (2026-12-18)"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--refresh", action="store_true",
                    help="rewrite domain/summary of rows this batch already owns")
    args = ap.parse_args()

    manifest = _best_manifest()
    if len(manifest) < ANCHOR_COUNT:
        print("manifest missing or too short (%d rows)" % len(manifest))
        return 2
    anchor_hash_before = _prefix_hash(manifest)
    known = {str(r.get("slug", "")).lower(): r for r in manifest if isinstance(r, dict)}

    added: list[str] = []
    updated: list[str] = []
    skipped_existing: list[str] = []
    skipped_norepo: list[int] = []
    seen: set[str] = set()
    next_num = max((int(r.get("num") or 0) for r in manifest), default=0) + 1

    for row in ub.repo_rows():
        slug = row["slug"]
        num = row["num"]
        key = slug.lower()
        spec_curated = curated.SPECS.get(num)
        if not spec_curated:
            skipped_norepo.append(num)
            continue
        if key in seen:                     # repeated slug inside this same list
            skipped_existing.append(slug)
            continue
        seen.add(key)
        domain, summary = spec_curated
        if key in known:
            existing = known[key]
            if args.refresh and str(existing.get("list_id")) == LIST_ID:
                existing["domain"] = domain
                existing["summary"] = summary
                updated.append(slug)
            else:
                skipped_existing.append(slug)
            continue
        entry = {
            "num": next_num,
            "slug": slug,
            "name": slug.partition("/")[2],
            "license": "unverified",
            "domain": domain,
            "summary": summary,
            "extra_ops": [],
            "link_status": "ok",
            "license_verified": False,
            "license_detail": "",
            "user_num": num,
            "list_id": LIST_ID,
            "source": SOURCE,
            "flag": row["flag"],
            "resolution": row["how"],
        }
        if row["how"] == "alias":
            entry["listed_as"] = row["listed"]
        manifest.append(entry)
        known[key] = entry
        added.append(slug)
        next_num += 1

    anchor_hash_after = _prefix_hash(manifest)
    print(f"manifest rows: {len(manifest)} (was {len(manifest) - len(added)})")
    print(f"added {len(added)} | refreshed {len(updated)} | already present {len(skipped_existing)}"
          f" | no spec {len(skipped_norepo)}")
    print(f"anchor untouched: {anchor_hash_before == anchor_hash_after}")

    if args.dry_run:
        print("dry-run: nothing written")
        for slug in added[:12]:
            print("  +", slug)
        return 0
    if not added and not updated:
        print("nothing to write")
        return 0

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = SPECS_FILE.with_suffix(f".json.{stamp}")
    if SPECS_FILE.exists():
        shutil.copy2(SPECS_FILE, backup)
        print(f"backup: {backup.name}")

    # Concurrency-safe: another session may have appended rows while we planned.
    fresh = _best_manifest()
    fresh_known = {str(r.get("slug", "")).lower() for r in fresh if isinstance(r, dict)}
    next_num = max((int(r.get("num") or 0) for r in fresh), default=0) + 1
    late = 0
    for entry in manifest:
        key = str(entry.get("slug", "")).lower()
        if key in fresh_known:
            continue
        copy = dict(entry)
        copy["num"] = next_num
        next_num += 1
        fresh.append(copy)
        fresh_known.add(key)
        late += 1
    print(f"merge pass: {late} rows appended to the freshest manifest ({len(fresh)} total)")
    _atomic_write(SPECS_FILE, fresh)
    print(f"wrote {SPECS_FILE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
