#!/usr/bin/env python3
"""Seed the empire manifest with Hassan's 650n list (#1-#500, 2026-12-19) — merge-safe.

Rules (same as the 650 / 650d / 650m seeders):

* rows already in the manifest are never rewritten (an earlier list owns them);
* the 550 anchor rows are asserted untouched (prefix hash compared);
* new rows are appended so the manifest and the canon tell the same story;
* licence truth starts as the GitHub API SPDX id and is upgraded later from the
  real LICENSE file inside a clone (`scripts/apply_650n_licenses.py`), never
  guessed;
* a row with no verifiable upstream repo is not seeded (it is reported).

    python scripts/seed_lesson_650n_specs.py --dry-run
    python scripts/seed_lesson_650n_specs.py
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

from brain import lesson_650n_specs as curated  # noqa: E402
from brain import user_batch_650n as ub  # noqa: E402

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
BAK_FILE = ROOT / "brain" / "data" / "empire_specs.bak.json"
ANCHOR_COUNT = 550
LIST_ID = "650n"
SOURCE = "user list 650n (2026-12-19)"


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
    """Write via temp file, retrying the replace — other sessions write this file too."""
    import time
    payload = json.dumps(rows, indent=1, ensure_ascii=False)
    tmp = path.with_suffix(path.suffix + ".tmp")
    last_err = None
    for attempt in range(30):
        try:
            tmp.write_text(payload, encoding="utf-8")
            os.replace(tmp, path)
            return
        except PermissionError as exc:
            last_err = exc
            time.sleep(1.5 + attempt * 0.5)
        except FileNotFoundError as exc:
            last_err = exc
            time.sleep(1.0)
    raise last_err if last_err else RuntimeError("could not write manifest")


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
            "license": row.get("license") or "unverified",
            "domain": domain,
            "summary": summary,
            "extra_ops": [],
            "link_status": "ok",
            "license_verified": False,
            "license_source": "api-metadata" if row.get("license") else "none",
            "license_detail": "",
            "user_num": num,
            "list_id": LIST_ID,
            "source": SOURCE,
            "flag": row["flag"],
            "resolution": "alias" if row["how"] == "alias" else "direct",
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

    # Concurrency-safe: another session may append rows while we write.  Merge
    # into the FRESHEST manifest, write it, then read back and prove our rows
    # survived; if a concurrent writer overwrote them, merge again and retry.
    our_slugs = {str(e.get("slug", "")).lower() for e in manifest
                 if str(e.get("list_id")) == LIST_ID}
    for attempt in range(1, 6):
        fresh = _best_manifest()
        fresh_known = {str(r.get("slug", "")).lower() for r in fresh if isinstance(r, dict)}
        if our_slugs <= fresh_known:
            print(f"merge pass: all {len(our_slugs)} 650n rows already present (attempt {attempt})")
            return 0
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
        print(f"merge pass {attempt}: {late} rows appended to the freshest manifest ({len(fresh)} total)")
        _atomic_write(SPECS_FILE, fresh)
        check = _best_manifest()
        check_known = {str(r.get("slug", "")).lower() for r in check if isinstance(r, dict)}
        if our_slugs <= check_known:
            print(f"wrote {SPECS_FILE} ({len(check)} rows, {len(our_slugs)} owned by 650n)")
            return 0
        print(f"merge pass {attempt}: a concurrent writer replaced the manifest — retrying")
    print("could not confirm 650n rows in the manifest after 5 attempts")
    return 1


if __name__ == "__main__":
    sys.exit(main())
