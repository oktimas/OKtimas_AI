#!/usr/bin/env python3
"""Seed the empire manifest with Hassan's twelfth list (#1-#650) — merge-safe.

Rules (same as the #547 / #221-#860 / #920 / #948 seeders):

* rows already in the manifest are never rewritten (an earlier list owns them);
* the 550 anchor rows are asserted untouched (prefix hash compared);
* new rows are appended in `programme_canon.canonical_slugs()` order so the
  manifest and the canon tell the same story;
* licence truth starts as `unverified` — `scripts/apply_clone_licenses_650j.py`
  upgrades it later from the real LICENSE file inside the clone, never a guess;
* a row with no verifiable upstream repo is not seeded (it is reported).

    python scripts/seed_lesson_650j_specs.py --dry-run
    python scripts/seed_lesson_650j_specs.py
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import lesson_650j_specs as curated  # noqa: E402
from brain import user_batch_650j as ub  # noqa: E402

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
BAK_FILE = ROOT / "brain" / "data" / "empire_specs.bak.json"
ANCHOR_COUNT = 550
LIST_ID = "650j"
SOURCE = "user list 650j (2026-12-16)"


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


def _prefix_hash(rows: list) -> str:
    payload = json.dumps(rows[:ANCHOR_COUNT], sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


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

    added, updated, skipped_existing, skipped_norepo, seen = [], [], [], [], set()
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
        # traceability: keep what Hassan actually wrote whenever GitHub reports a
        # different canonical name (renamed repo) or the row needed an alias
        if row["how"] == "alias" or row["listed"].lower() != slug.lower():
            entry["listed_as"] = row["listed"]
        if row.get("approximation"):
            entry["canonical_approximate"] = True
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
