#!/usr/bin/env python3
"""Repair manifest rows whose batch metadata drifted from their own list.

Some rows were seeded by a "curated" path and carry the wrong `source` string
and no licence evidence, which makes the batch tests (correctly) fail.  This
script fixes the *metadata* only — it never invents a slug or a licence:

* `source` is restored to the batch's own string;
* the licence is read from the real upstream LICENSE file (via the audited
  `scripts/licence_file_proof.read_licence`); if no file is readable the row is
  left `unverified` with the reason instead of a guess.

    python scripts/repair_batch_row_metadata.py --dry-run
    python scripts/repair_batch_row_metadata.py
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
sys.path.insert(0, str(ROOT / "scripts"))

from licence_file_proof import read_licence  # noqa: E402

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"

# batch -> {slug: expected source string}
BATCHES = {
    "650c": "user list 650c (2026-12-10)",
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    rows = [r for r in json.loads(SPECS_FILE.read_text(encoding="utf-8")) if isinstance(r, dict)]
    changed = []
    for row in rows:
        list_id = str(row.get("list_id") or "")
        expected = BATCHES.get(list_id)
        if not expected:
            continue
        touched = False
        if str(row.get("source") or "") != expected:
            row["source"] = expected
            touched = True
        if not row.get("license_source") or str(row.get("license_source")) in ("unset", "none"):
            found = read_licence(str(row["slug"]))
            if found:
                row.update({"license": found["license"],
                            "license_verified": True,
                            "license_source": found["license_source"],
                            "license_detail": found["license_detail"],
                            "license_evidence": found["evidence"]})
            else:
                row.update({"license": row.get("license") or "unverified",
                            "license_verified": False,
                            "license_source": "no-file",
                            "license_detail": "no LICENSE file readable at HEAD"})
            touched = True
        if touched:
            changed.append(row["slug"])

    print("rows repaired: %d" % len(changed))
    for slug in changed[:20]:
        print("  ", slug)
    if args.dry_run or not changed:
        print("dry-run: nothing written" if args.dry_run else "nothing to write")
        return 0
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = SPECS_FILE.with_suffix(".json.repair_%s" % stamp)
    shutil.copy2(SPECS_FILE, backup)
    print("backup:", backup.name)
    tmp = SPECS_FILE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, SPECS_FILE)
    print("wrote", SPECS_FILE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
