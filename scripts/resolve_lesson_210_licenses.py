#!/usr/bin/env python3
"""File-proof licences for Hassan's tenth list (210 rows) — new rows only.

The GitHub API answer (`spdx_id`) is metadata, not proof: for renamed/hosted
repos it is often `NOASSERTION`.  This script reads the real LICENSE file from
`raw.githubusercontent.com/<canonical>/HEAD/<name>` for every row that is
actually going to be seeded, classifies it with the audited local classifier
(`brain.license_detect.classify`) and records the evidence URL.

    python scripts/resolve_lesson_210_licenses.py            # new rows only
    python scripts/resolve_lesson_210_licenses.py --all      # every verified row

Output: brain/data/empire_batch_210_licenses.json
    {"rows": {"<num>": {"slug", "license", "verified", "license_source",
                        "license_detail", "evidence"}}}
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from licence_file_proof import read_licence  # noqa: E402  (reuse, never duplicate)

STATUS_FILE = ROOT / "brain" / "data" / "empire_batch_210_status.json"
OUT_FILE = ROOT / "brain" / "data" / "empire_batch_210_licenses.json"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args()

    status = json.loads(STATUS_FILE.read_text(encoding="utf-8"))
    rows = status.get("rows") or []
    wanted = [r for r in rows if args.all or r.get("verdict") == "new"]

    ledger: dict = {}
    if OUT_FILE.exists():
        try:
            ledger = json.loads(OUT_FILE.read_text(encoding="utf-8")).get("rows", {})
        except Exception:
            ledger = {}

    proven = missing = 0
    for row in wanted:
        key = str(row["num"])
        if key in ledger and ledger[key].get("license_source") == "file":
            proven += 1
            continue
        slug = row.get("canonical") or row.get("listed_as")
        found = read_licence(slug)
        if found:
            ledger[key] = {"slug": slug, **found}
            proven += 1
            print("  ok   %-45s %s  (%s)" % (slug, found["license"], found["evidence"]))
        else:
            api = row.get("license") or "NOASSERTION"
            ledger[key] = {
                "slug": slug,
                "license": "unverified" if api in ("NOASSERTION", "NONE", "") else api,
                "verified": False,
                "license_source": "api-metadata",
                "license_detail": "no LICENSE file readable at HEAD; GitHub says %s" % api,
                "evidence": "https://api.github.com/repos/%s" % slug,
            }
            missing += 1
            print("  none %-45s api=%s" % (slug, api))

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "list_id": "210",
        "checked": len(wanted),
        "file_proven": sum(1 for v in ledger.values() if v.get("license_source") == "file"),
        "rows": {k: ledger[k] for k in sorted(ledger, key=lambda x: int(x))},
    }
    OUT_FILE.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
    print("checked %d | file-proven %d | metadata-only %d"
          % (len(wanted), payload["file_proven"], missing))
    print("wrote", OUT_FILE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
