#!/usr/bin/env python3
"""Put `brain/data/empire_specs.json` into `programme_canon` order (numbers 1..N).

Why: several sessions append rows to the same manifest, so the file order drifts
away from the canonical programme order.  Rows are never invented, dropped or
rewritten — this is a **pure permutation plus a gap-free renumber**, which is
exactly what `tests/test_empire_batch_760/905/650e` assert.

Safety:

* a timestamped backup is written next to the manifest;
* the row set is verified identical before and after (same slugs, same count);
* rows that are not in the canon are kept, at the end, in their original order;
* the write is atomic (`os.replace`);
* the 550-row anchor is checked before and after (its order must not move).

    python scripts/reorder_manifest_to_canon.py --dry-run
    python scripts/reorder_manifest_to_canon.py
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

from brain import programme_canon as canon  # noqa: E402

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
ANCHOR_COUNT = 550


def _load() -> list:
    return json.loads(SPECS_FILE.read_text(encoding="utf-8"))


def _prefix_hash(rows: list) -> str:
    payload = json.dumps(rows[:ANCHOR_COUNT], sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    rows = _load()
    order = {s.lower(): i for i, s in enumerate(canon.canonical_slugs())}
    rows = [r for r in rows if isinstance(r, dict)]
    before_slugs = [str(r.get("slug", "")).lower() for r in rows]
    anchor_before = _prefix_hash(rows)

    known = [(order[str(r.get("slug", "")).lower()], i, r) for i, r in enumerate(rows)
             if str(r.get("slug", "")).lower() in order]
    unknown = [r for r in rows if str(r.get("slug", "")).lower() not in order]
    known.sort(key=lambda t: (t[0], t[1]))
    ordered = [r for _pos, _i, r in known] + unknown

    for pos, row in enumerate(ordered, 1):
        row["num"] = pos

    after_slugs = [str(r.get("slug", "")).lower() for r in ordered]
    same_set = sorted(before_slugs) == sorted(after_slugs)
    anchor_after = _prefix_hash(ordered)
    moved = sum(1 for a, b in zip(before_slugs, after_slugs) if a != b)

    numbers = [r.get("num") for r in ordered]
    numbered = numbers == list(range(1, len(ordered) + 1))
    print("rows %d | in canon %d | not in canon %d (kept at the end)"
          % (len(ordered), len(known), len(unknown)))
    print("same slug set: %s | anchor untouched: %s | rows that move: %d | "
          "numbers 1..N: %s" % (same_set, anchor_before == anchor_after, moved, numbered))
    if not same_set:
        print("REFUSING: the permutation changed the row set")
        return 2
    if args.dry_run:
        print("dry-run: nothing written")
        return 0
    if moved == 0 and numbered:
        print("already in canon order with gap-free numbers — nothing to write")
        return 0

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = SPECS_FILE.with_suffix(".json.reorder_%s" % stamp)
    shutil.copy2(SPECS_FILE, backup)
    print("backup:", backup.name)
    tmp = SPECS_FILE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(ordered, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, SPECS_FILE)
    print("wrote", SPECS_FILE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
