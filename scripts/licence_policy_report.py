"""Summarise licence policy for the #221-#860 batch (evidence, no guessing).

Prints, for the curated rows:
  * the licence histogram,
  * the copyleft rows (integration allowed as a native re-implementation with
    attribution, because no upstream code is copied),
  * the rows BLOCKED for any code reuse (no licence / repo gone / restrictive),
so the report can state the truth instead of "all compatible".
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import batch_221_860_specs as curated  # noqa: E402

LICENCE_FILE = ROOT / "brain" / "data" / "empire_batch_221_860_licenses.json"

PERMISSIVE = {"MIT", "Apache-2.0", "BSD-3-Clause", "BSD-2-Clause", "ISC", "MPL-2.0",
              "Unlicense", "CC0-1.0", "0BSD", "BlueOak-1.0.0", "Zlib", "EPL-2.0"}
COPYLEFT = {"GPL-2.0", "GPL-3.0", "LGPL-2.1", "LGPL-3.0", "AGPL-3.0", "Custom/Other"}
RESTRICTED = {"BUSL-1.1", "Elastic-2.0", "SSPL-1.0", "NPSL", "CC-BY-NC-4.0"}
NO_GRANT = {"NONE", "unverified"}


def main() -> int:
    records = {str(r.get("slug", "")).lower(): r
               for r in json.loads(LICENCE_FILE.read_text(encoding="utf-8"))}
    slugs = curated.curated_slugs()
    rows = []
    for slug in slugs:
        record = records.get(slug.lower(), {})
        rows.append({"slug": slug,
                     "license": record.get("license", "unverified"),
                     "detail": record.get("license_detail", ""),
                     "verified": bool(record.get("license_verified")),
                     "policy": record.get("policy", "")})

    hist = Counter(r["license"] for r in rows)
    buckets = {"permissive": [], "copyleft": [], "restricted": [], "no-grant": []}
    for row in rows:
        licence = row["license"]
        if row["policy"] == "blocked" or licence in NO_GRANT:
            buckets["no-grant"].append(row)
        elif licence in RESTRICTED:
            buckets["restricted"].append(row)
        elif licence in COPYLEFT:
            buckets["copyleft"].append(row)
        elif licence in PERMISSIVE:
            buckets["permissive"].append(row)
        else:
            buckets["copyleft"].append(row)

    print("curated rows:", len(rows))
    print("licence histogram:", dict(hist.most_common()))
    print()
    for name, items in buckets.items():
        print("%-12s %3d" % (name, len(items)))
    print()
    print("RESTRICTED (review before any reuse):")
    for row in buckets["restricted"]:
        print("  %-42s %-14s %s" % (row["slug"][:42], row["license"], row["detail"][:70]))
    print()
    print("NO GRANT (pattern-level only, no code reuse, user decision needed):")
    for row in buckets["no-grant"]:
        print("  %-42s %-14s %s" % (row["slug"][:42], row["license"], row["detail"][:70]))
    print()
    print("COPYLEFT (attribution + notice; no upstream code copied):")
    for row in buckets["copyleft"]:
        print("  %-42s %-14s" % (row["slug"][:42], row["license"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())