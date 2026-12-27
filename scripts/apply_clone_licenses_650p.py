#!/usr/bin/env python3
"""Set licence truth for Hassan's "-pro" list (650p) from the REAL licence file.

Same three tiers as the 650c pass, most authoritative first — never a guess:

    1. LICENSE / COPYING / LICENCE file in the clone's working tree
    2. `git show HEAD:<file>` inside the clone (works for treeless clones too,
       git fetches just that blob on demand)
    3. GitHub API `license.spdx_id` from the verification pass — recorded as
       `api-metadata`, and `license_verified` stays False

Only rows this batch owns in the manifest are touched; the 629 rows an earlier
list already bridged keep their existing licence record.  Rows where nothing is
found keep `license = "unverified"` with a reason.

    python scripts/apply_clone_licenses_650p.py --dry-run
    python scripts/apply_clone_licenses_650p.py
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

from scripts.apply_clone_licenses_650c import (  # noqa: E402
    INVENTORY,
    clone_dirs,
    read_license,
)

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
CLONE_STATE = ROOT / "repo_sync" / "state" / "clone_650p.json"
LEDGER = ROOT / "repo_sync" / "LICENSE_LEDGER.md"
CHECK = ROOT / "brain" / "data" / "empire_batch_650p_url_check.json"
ALIASES = ROOT / "brain" / "data" / "empire_batch_650p_aliases.json"
OUT = ROOT / "brain" / "data" / "empire_batch_650p_licenses.json"
LIST_ID = "650p"


def _dirs() -> dict:
    """clone_dirs() for the 650c store plus this batch's own clone state."""
    out = clone_dirs()
    if CLONE_STATE.exists():
        try:
            data = json.loads(CLONE_STATE.read_text(encoding="utf-8"))
            for slug, meta in (data.get("repos") or {}).items():
                d = meta.get("dir")
                if d and meta.get("status") in ("cloned", "already-cloned"):
                    out[slug.lower()] = Path(d)
        except Exception:
            pass
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    rows = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    mine = [r for r in rows if r.get("list_id") == LIST_ID]
    dirs = _dirs()

    check = json.loads(CHECK.read_text(encoding="utf-8"))["rows"]
    api = {v["slug"].lower(): v.get("license", "")
           for v in check.values() if v.get("status") == "ok" and v.get("resolved")}
    api.update({v["slug"].lower(): v.get("license", "")
                for v in check.values() if v.get("status") == "ok"})
    aliases = json.loads(ALIASES.read_text(encoding="utf-8"))["aliases"]
    api.update({v["slug"].lower(): v.get("license", "") for v in aliases.values()})

    report: dict = {}
    counts: dict = {}
    for r in mine:
        slug = r["slug"]
        key = slug.lower()
        dirpath = dirs.get(key)
        spdx, source, detail = "", "", ""
        if dirpath and dirpath.exists():
            spdx, source, detail = read_license(dirpath)
        if not spdx:
            api_spdx = api.get(key, "")
            if api_spdx and api_spdx != "NOASSERTION":
                spdx, source, detail = api_spdx, "api-metadata", "github api license.spdx_id"
        if spdx:
            r["license"] = spdx
            r["license_verified"] = source in ("file", "git-show")
            r["license_detail"] = detail
            r["license_source"] = source
        else:
            r["license"] = "unverified"
            r["license_verified"] = False
            r["license_detail"] = "no LICENSE file found in clone and no api metadata"
            r["license_source"] = "none"
        report[slug] = {"license": r["license"], "verified": r["license_verified"],
                        "source": r["license_source"], "detail": r["license_detail"],
                        "clone": str(dirpath) if dirpath else ""}
        counts[r["license_source"]] = counts.get(r["license_source"], 0) + 1

    print(f"rows owned by {LIST_ID}: {len(mine)} | sources: {counts}")
    if args.dry_run:
        for slug, v in list(report.items())[:12]:
            print("  ", slug, v["license"], v["source"])
        print("dry-run: nothing written")
        return 0

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    if SPECS_FILE.exists():
        shutil.copy2(SPECS_FILE, SPECS_FILE.with_suffix(f".json.{stamp}"))
    tmp = SPECS_FILE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, SPECS_FILE)
    OUT.write_text(json.dumps({"generated_at": datetime.now().isoformat(timespec="seconds"),
                               "rows": report}, indent=1, ensure_ascii=False), encoding="utf-8")

    lines = ["", f"## Batch 650p — {datetime.now().strftime('%Y-%m-%d %H:%M')} "
                 f"({len(mine)} rows owned)", "",
             "| repo | licence | verified | source | evidence |", "|---|---|---|---|---|"]
    for slug in sorted(report):
        v = report[slug]
        lines.append(f"| `{slug}` | {v['license']} | {v['verified']} | {v['source']} | "
                     f"{v['detail'][:90].replace('|', '/')} |")
    with LEDGER.open("a", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    print(f"wrote {SPECS_FILE}")
    print(f"wrote {OUT}")
    print(f"appended {len(report)} rows to {LEDGER}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
