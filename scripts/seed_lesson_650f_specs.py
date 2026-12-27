#!/usr/bin/env python3
"""Seed the empire manifest with Hassan's frameworks list (#1-#650).

Same merge-safe contract as the #920 seeder:

* rows already in the manifest are never rewritten (another session/earlier list
  may own them);
* the 550 anchor prefix is hash-checked and never touched;
* licence starts `unverified` — `scripts/apply_clone_licenses_*.py` upgrades it
  from a real LICENSE file later, never by guessing;
* before writing, the freshest manifest is re-read and only still-missing slugs
  are appended (other sessions write this file too).

    python scripts/seed_lesson_650f_specs.py --dry-run
    python scripts/seed_lesson_650f_specs.py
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

from brain import lesson_650f_specs as curated  # noqa: E402
from brain import user_batch_650f as ub  # noqa: E402

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
BAK_FILE = ROOT / "brain" / "data" / "empire_specs.bak.json"
ANCHOR_COUNT = 550
LIST_ID = "650F"
SOURCE = "user list 650F (2026-12-10)"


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


def _display(slug: str) -> str:
    try:
        from scripts.gen_lesson_650f import name_of
        return name_of(slug)[0]
    except Exception:
        return slug.partition("/")[2]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    manifest = _best_manifest()
    if len(manifest) < ANCHOR_COUNT:
        print("manifest missing/too short:", len(manifest))
        return 2
    anchor_before = _prefix_hash(manifest)
    known = {str(r.get("slug", "")).lower() for r in manifest if isinstance(r, dict)}

    planned: list[dict] = []
    skipped = 0
    for row in ub.repo_rows():
        key = row["slug"].lower()
        if key in known:
            skipped += 1
            continue
        spec = curated.SPECS.get(row["num"])
        if not spec:
            continue
        domain, summary = spec
        planned.append({
            "slug": row["slug"],
            "name": _display(row["slug"]),
            "license": "unverified",
            "domain": domain,
            "summary": summary,
            "extra_ops": [],
            "link_status": "unchecked",
            "license_verified": False,
            "license_detail": "",
            "user_num": row["num"],
            "list_id": LIST_ID,
            "source": SOURCE,
            "flag": row["flag"],
        })
        known.add(key)

    print(f"new rows planned: {len(planned)} | already present: {skipped}")
    if args.dry_run:
        for entry in planned[:8]:
            print("  +", entry["slug"], "->", entry["domain"])
        return 0
    if not planned:
        print("nothing to add")
        return 0

    # concurrency-safe merge: re-read, append only what is still missing
    fresh = _best_manifest()
    fresh_known = {str(r.get("slug", "")).lower() for r in fresh if isinstance(r, dict)}
    next_num = max((int(r.get("num") or 0) for r in fresh), default=0) + 1
    added = 0
    for entry in planned:
        if entry["slug"].lower() in fresh_known:
            continue
        copy = dict(entry)
        copy["num"] = next_num
        next_num += 1
        fresh.append(copy)
        fresh_known.add(entry["slug"].lower())
        added += 1
    anchor_after = _prefix_hash(fresh)
    print(f"anchor untouched: {anchor_before == anchor_after} | appended: {added}")

    if SPECS_FILE.exists():
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup = SPECS_FILE.with_suffix(f".json.{stamp}")
        shutil.copy2(SPECS_FILE, backup)
        print("backup:", backup.name)
    _atomic_write(SPECS_FILE, fresh)
    print("manifest rows:", len(fresh))
    return 0


if __name__ == "__main__":
    sys.exit(main())
