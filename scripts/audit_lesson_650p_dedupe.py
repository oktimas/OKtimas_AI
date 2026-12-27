#!/usr/bin/env python3
"""Dedupe audit for Hassan's "-pro" list (650p) against the existing programme.

Reads BOTH evidence files (verification + verified aliases) so the numbers are
the final, honest ones — not the first-pass ones with 15 unresolved rows — and
answers:

  1. how many resolved unique slugs this list lands on
  2. how many rows this batch added vs. how many an earlier list already owned
  3. which rows point at the same upstream repo as another row in this list

The manifest is read *after* seeding, so "this batch owns" is identified by the
row's `source` marker, not by absence from the manifest.

Writes `brain/data/empire_batch_650p_dedupe.json` and prints a short table.

    python scripts/audit_lesson_650p_dedupe.py
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / "brain" / "data" / "empire_batch_650p_url_check.json"
ALIAS = ROOT / "brain" / "data" / "empire_batch_650p_aliases.json"
SPECS = ROOT / "brain" / "data" / "empire_specs.json"
OUT = ROOT / "brain" / "data" / "empire_batch_650p_dedupe.json"
SOURCE = "user list 650p (2026-12-18)"


def _resolved() -> dict[int, str]:
    """num -> verified slug, merging the check pass and the alias pass."""
    check = json.loads(CHECK.read_text(encoding="utf-8"))["rows"]
    out: dict[int, str] = {}
    for num, rec in check.items():
        if rec.get("status") == "ok" and rec.get("resolved"):
            out[int(num)] = rec["resolved"]
    if ALIAS.exists():
        aliases = json.loads(ALIAS.read_text(encoding="utf-8")).get("aliases", {})
        for num, rec in aliases.items():
            out[int(num)] = rec["slug"]
    return out


def main() -> int:
    resolved = _resolved()
    specs = json.loads(SPECS.read_text(encoding="utf-8"))
    known: dict[str, dict] = {}
    for r in specs:
        slug = str(r.get("slug", "")).strip().lower()
        if slug and slug not in known:
            known[slug] = r

    by_slug: dict[str, list[int]] = defaultdict(list)
    for num, slug in resolved.items():
        by_slug[slug.lower()].append(num)

    dupes = {s: sorted(v) for s, v in by_slug.items() if len(v) > 1}
    no_upstream = sorted(set(range(1, 651)) - set(resolved))
    mine = sorted(str(r["slug"]).lower() for r in specs
                  if str(r.get("source", "")) == SOURCE)

    # Which earlier list owns the slug (after seeding, every resolved slug is in
    # the manifest; the 19 fresh ones are the rows this batch seeded).
    owners: dict[str, int] = defaultdict(int)
    for s in by_slug:
        row = known.get(s)
        if row is None:
            owners["NOT-IN-MANIFEST"] += 1
            continue
        if str(row.get("source", "")) == SOURCE:
            owners["this-batch(650p)"] += 1
        else:
            owners[str(row.get("list_id") or row.get("source") or "anchor")] += 1

    payload = {
        "rows": 650,
        "resolved_rows": len(resolved),
        "unique_resolved_slugs": len(by_slug),
        "no_upstream_rows": len(no_upstream),
        "this_batch_owned_slugs": len(mine),
        "already_owned_before_this_batch_slugs": len(by_slug) - len(mine),
        "duplicate_upstream_slugs": dupes,
        "owners": dict(sorted(owners.items(), key=lambda kv: -kv[1])),
        "no_upstream_rows_list": no_upstream,
        "missing_from_manifest": sorted(s for s in by_slug if s not in known),
    }
    OUT.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")

    print(f"rows                          : {payload['rows']}")
    print(f"resolved rows                 : {payload['resolved_rows']}")
    print(f"unique resolved slugs         : {payload['unique_resolved_slugs']}")
    print(f"no upstream (honest 'none')   : {payload['no_upstream_rows']}")
    print(f"seeded by this batch (new)    : {payload['this_batch_owned_slugs']}")
    print(f"already owned by earlier lists: {payload['already_owned_before_this_batch_slugs']}")
    print(f"missing from manifest         : {len(payload['missing_from_manifest'])}")
    print(f"duplicate upstream slugs      : {len(dupes)}")
    for s, nums in sorted(dupes.items()):
        print(f"   {s}: rows {nums}")
    print("owners:", payload["owners"])
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
