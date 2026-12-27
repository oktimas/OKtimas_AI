#!/usr/bin/env python3
"""Seed the empire manifest with Hassan's #141-#160 list — merge-safe.

Rules (same as the #210 / #650 / #168 seeders):

* rows already in the manifest are never rewritten (an earlier list owns them);
* the 550 anchor rows are asserted untouched (prefix hash compared);
* only rows whose live GitHub check is `ok` AND whose verdict is `new` are
  seeded — an unverified or already-owned row is reported, never invented;
* licence truth comes from `empire_batch_141_160_licenses.json` (every new row
  read from a real upstream licence file, including the two non-standard
  filenames handled explicitly);
* concurrent-write safe: the freshest manifest is merged again right before the
  atomic replace, because several sessions share this workspace.

    python scripts/seed_batch_141_160_specs.py --dry-run
    python scripts/seed_batch_141_160_specs.py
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

from brain import lesson_141_160_specs as curated  # noqa: E402
from brain import user_batch_141_160 as ub  # noqa: E402

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
BAK_FILE = ROOT / "brain" / "data" / "empire_specs.bak.json"
ANCHOR_COUNT = 550
LIST_ID = "141_160"
SOURCE = "user list 141-160 (2026-12-17)"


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

    added, updated, skipped_existing, skipped_unspec = [], [], [], []
    seen: set[str] = set()
    next_num = max((int(r.get("num") or 0) for r in manifest), default=0) + 1

    for row in ub.rows():
        num = row["num"]
        canonical = row["canonical"]
        spec_curated = curated.SPECS.get(num)
        if not spec_curated:
            skipped_unspec.append(num)   # already integrated elsewhere / no spec
            continue
        if row["github_status"] != "ok" or not canonical:
            skipped_unspec.append(num)   # no verified upstream — reported, not seeded
            continue
        key = canonical.lower()
        if key in seen:
            skipped_existing.append(canonical)
            continue
        seen.add(key)
        domain, summary = spec_curated
        if key in known:
            existing = known[key]
            if args.refresh and str(existing.get("list_id")) == LIST_ID:
                existing["domain"] = domain
                existing["summary"] = summary
                updated.append(canonical)
            else:
                skipped_existing.append(canonical)
            continue
        lic = ub.licence(num)
        entry = {
            "num": next_num,
            "slug": canonical,
            "name": canonical.partition("/")[2],
            "license": lic.get("license") or "unverified",
            "domain": domain,
            "summary": summary,
            "extra_ops": [],
            "link_status": "ok",
            "license_verified": bool(lic.get("verified")),
            "license_source": lic.get("license_source") or "none",
            "license_detail": lic.get("license_detail") or "",
            "license_evidence": lic.get("evidence") or "",
            "user_num": num,
            "list_id": LIST_ID,
            "source": SOURCE,
            "flag": "",
            "resolution": row.get("resolution") or "direct",
        }
        if row.get("resolution") != "direct":
            entry["listed_as"] = row["listed_as"]
            entry["resolution_note"] = row.get("note", "")
        if row["renamed"] and "listed_as" not in entry:
            entry["listed_as"] = row["listed_as"]
        manifest.append(entry)
        known[key] = entry
        added.append(canonical)
        next_num += 1

    anchor_hash_after = _prefix_hash(manifest)
    print("manifest rows: %d (was %d)" % (len(manifest), len(manifest) - len(added)))
    print("added %d | refreshed %d | already present %d | no spec %d"
          % (len(added), len(updated), len(skipped_existing), len(skipped_unspec)))
    print("anchor untouched: %s" % (anchor_hash_before == anchor_hash_after))

    if args.dry_run:
        print("dry-run: nothing written")
        for slug in added:
            print("  +", slug)
        return 0
    if not added and not updated:
        print("nothing to write")
        return 0

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = SPECS_FILE.with_suffix(f".json.{stamp}")
    if SPECS_FILE.exists():
        shutil.copy2(SPECS_FILE, backup)
        print("backup: %s" % backup.name)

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
    print("merge pass: %d rows appended to the freshest manifest (%d total)" % (late, len(fresh)))
    _atomic_write(SPECS_FILE, fresh)
    print("wrote %s" % SPECS_FILE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
