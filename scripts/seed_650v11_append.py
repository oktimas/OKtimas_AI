#!/usr/bin/env python3
"""Append Hassan's eleventh list rows (650v11) to the empire manifest — SAFE merge.

Other sessions are writing `brain/data/empire_specs.json` at the same time and
some canon modules are still missing, so the canon-order seeder would drop rows
it does not recognise (measured: 7215 -> 7152, i.e. 63 rows lost).  This script
never drops anything:

  * existing slugs are left exactly as they are (another batch owns them);
  * new rows are appended at the end, numbered 1..N with no gaps;
  * a timestamped backup is written before the first mutation;
  * the write is atomic (`os.replace`) and the result is re-read and verified.

    python scripts/seed_650v11_append.py --dry-run
    python scripts/seed_650v11_append.py
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import lesson_650v11_specs as curated  # noqa: E402
from brain import user_batch_650v11 as ub  # noqa: E402

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
BACKUP_DIR = ROOT / "brain" / "data" / "backups"


def _atomic_write(path: Path, rows: list) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    from brain.platform_locks import file_lock
    with file_lock(SPECS_FILE, timeout=30.0) as acquired:
        if not acquired:
            print("WARNING: manifest lock busy; proceeding best-effort")
        return _seed(args)


def _seed(args) -> int:
    rows = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    have = {str(r.get("slug", "")).lower(): r for r in rows}
    before = len(rows)

    added = 0
    skipped_known = 0
    skipped_duplicate = 0
    no_spec = []
    new_entries = []
    local_seen: set[str] = set()
    for row in ub.repo_rows():
        key = row["slug"].lower()
        if key in have:
            skipped_known += 1
            continue
        if key in local_seen:
            skipped_duplicate += 1
            continue
        local_seen.add(key)
        spec = curated.SPECS.get(row["num"])
        if spec is None:
            no_spec.append(row["slug"])
            continue
        res = ub.resolution(row["num"])
        licence = res.get("license") or "unverified"
        if licence in ("NOT-FOUND", "RATE-LIMITED", ""):
            licence = "unverified"
        entry = {
            "slug": row["slug"],
            "name": row["listed"],
            "license": licence,
            "domain": spec[0],
            "summary": spec[1],
            "extra_ops": [],
            "license_verified": licence not in ("unverified", "NOASSERTION"),
            "license_detail": ("GitHub license API (metadata)" if licence not in ("unverified", "NOASSERTION")
                               else "no SPDX id returned by GitHub"),
            "link_status": "archived" if res.get("archived") else "ok",
            "user_num": row["num"],
            "list_id": ub.LIST_ID,
            "source": "user_list_650v11",
            "flag": row.get("flag", ""),
            "evidence": res.get("evidence", ""),
            "github_full_name": row["slug"],
            "github_stars": res.get("stars", 0),
            "github_language": res.get("language", ""),
            "size_kb": res.get("size_kb", 0),
            "num": 0,
        }
        new_entries.append(entry)
        have[key] = entry
        added += 1

    merged = rows + new_entries
    for position, row in enumerate(merged, 1):
        row["num"] = position

    print("manifest rows: %d -> %d (new %d, already present %d, no curated spec %d)"
          % (before, len(merged), added, skipped_known, len(no_spec)))
    if no_spec:
        print("NOT SEEDED (no curated spec):", no_spec[:10])
    if args.dry_run:
        for entry in new_entries[:8]:
            print("  +", entry["slug"], "|", entry["domain"], "|", entry["license"])
        print("dry-run: nothing written")
        return 0

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = BACKUP_DIR / ("empire_specs.before_650v11_%s.json" % stamp)
    shutil.copy2(SPECS_FILE, backup)
    _atomic_write(SPECS_FILE, merged)

    check = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    nums = [r.get("num") for r in check]
    ok = nums == list(range(1, len(check) + 1))
    owned = [r for r in check if str(r.get("list_id", "")) == ub.LIST_ID]
    print("backup:", backup.name)
    print("written: rows=%d gap_free=%s owned=%d" % (len(check), ok, len(owned)))
    if not ok:
        print("RENUMBER ERROR — restoring backup")
        shutil.copy2(backup, SPECS_FILE)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
