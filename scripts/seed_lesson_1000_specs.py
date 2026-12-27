# -*- coding: utf-8 -*-
"""Seed the empire manifest with Hassan's 1000-repo list (2026-12-16).

Rules (same as the #547 / #948 seeders, plus one stricter guard):

* rows already in the manifest are never rewritten (another session may own them);
* the 550 anchor rows are asserted untouched;
* new rows are appended in `programme_canon.canonical_slugs()` order, so the
  manifest and the canon tell the same story;
* licence truth comes from `brain/data/empire_lesson_1000_licenses.json`;
  an unresolved repo is seeded `unverified`, never guessed;
* a new row without a curated domain aborts the run (no silent "general");
* the domain is asserted to exist in `brain.empire_repos.DOMAIN_OPS`, so the
  generated module can only advertise ops the engines really have.

    python scripts/seed_lesson_1000_specs.py --dry-run
    python scripts/seed_lesson_1000_specs.py
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import lesson_1000_specs as curated  # noqa: E402
from brain import user_batch_1000 as ub  # noqa: E402

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
BAK_FILE = ROOT / "brain" / "data" / "empire_specs.bak.json"
LICENSE_FILE = ROOT / "brain" / "data" / "empire_lesson_1000_licenses.json"
ANCHOR_COUNT = 550
BAD_LICENCES = ("NOT-FOUND", "RATE-LIMITED", "")


def _load(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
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
    ap.add_argument("--refresh", action="store_true",
                    help="rewrite domain/summary/licence of rows this batch owns")
    args = ap.parse_args()

    from brain.empire_repos import DOMAIN_OPS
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
    by_slug = ub.by_slug()
    next_num = max([int(r.get("num") or 0) for r in manifest] + [0]) + 1
    added = 0
    refused = []
    for slug in order:
        key = slug.lower()
        if key in have:
            continue
        row = by_slug.get(key)
        if row is None:
            continue                      # not this batch's repo
        spec = curated.SPECS.get(row["num"])
        if spec is None:
            refused.append((slug, "no curated spec"))
            continue
        domain = spec[0]
        if domain not in DOMAIN_OPS:
            refused.append((slug, "domain %r not in DOMAIN_OPS" % domain))
            continue
        if not row["domain"]:
            refused.append((slug, "no curated domain"))
            continue
        licrow = lic.get(key, {})
        license_id = str(licrow.get("license", "unverified")) or "unverified"
        if license_id in BAD_LICENCES:
            license_id = "unverified"
        have[key] = {
            "slug": row["slug"],
            "name": row["name"],
            "license": license_id,
            "domain": domain,
            "summary": spec[1],
            "extra_ops": list(curated.EXTRA_OPS.get(row["num"], ())),
            "license_verified": bool(licrow.get("verified", False)),
            "license_detail": licrow.get("detail", ""),
            "license_source": licrow.get("source", ""),
            "link_status": licrow.get("link_status", "unchecked"),
            "user_num": row["num"],
            "list_id": ub.LIST_ID,
            "source": row["source"],
            "flag": row["flag"],
            "num": next_num,
        }
        next_num += 1
        added += 1

    if refused:
        print("REFUSING — %d rows cannot be seeded honestly:" % len(refused))
        for slug, why in refused[:20]:
            print("  %-52s %s" % (slug, why))
        return 4

    # keep the existing file order, then append this batch in canonical order
    tail = [have[s.lower()] for s in order
            if s.lower() in have and s.lower() not in
            {str(r.get("slug", "")).lower() for r in manifest}]
    rows = list(manifest) + tail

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
                refreshed += 1

    slugs_now = [str(r.get("slug", "")).lower() for r in rows]
    if len(slugs_now) != len(set(slugs_now)):
        print("DUPLICATE SLUGS after merge — refusing to write")
        return 5
    if slugs_now[:ANCHOR_COUNT] != [s.lower() for s in ANCHOR]:
        print("ANCHOR MOVED after merge — refusing to write")
        return 6

    print("manifest rows: %d -> %d (added %d)" % (len(manifest), len(rows), added))
    if args.refresh:
        print("refreshed %d owned rows" % refreshed)
    if args.dry_run:
        return 0
    _atomic_write(SPECS_FILE, rows)
    print("wrote %s" % SPECS_FILE.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
