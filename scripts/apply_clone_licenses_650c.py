#!/usr/bin/env python3
"""Set licence truth for Hassan's eighth list from the REAL licence file.

Three tiers, most authoritative first — never a guess:

    1. LICENSE / COPYING / LICENCE file in the clone's working tree
    2. `git show HEAD:<file>` inside the clone (works for blobless clones too,
       git fetches just that blob on demand)
    3. GitHub API `license.spdx_id` from the verification pass — recorded as
       `api-metadata`, and `license_verified` stays False

Rows where nothing is found keep `license = "unverified"` with a reason.

    python scripts/apply_clone_licenses_650c.py --dry-run
    python scripts/apply_clone_licenses_650c.py
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650c as ub  # noqa: E402

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
CLONE_STATE = ROOT / "repo_sync" / "state" / "clone_650c.json"
INVENTORY = ROOT / "repo_sync" / "state" / "disk_inventory.json"
LEDGER = ROOT / "repo_sync" / "LICENSE_LEDGER.md"
OUT = ROOT / "brain" / "data" / "empire_batch_650c_licenses.json"

CANDIDATES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "LICENCE", "LICENCE.md",
              "COPYING", "COPYING.md", "COPYING.txt", "LICENSE-MIT", "LICENSE-APACHE")

# ordered: the first pattern that matches the licence text wins
PATTERNS = (
    ("AGPL-3.0", r"GNU AFFERO GENERAL PUBLIC LICENSE"),
    ("LGPL-3.0", r"GNU LESSER GENERAL PUBLIC LICENSE[\s\S]{0,200}Version 3"),
    ("LGPL-2.1", r"GNU LESSER GENERAL PUBLIC LICENSE[\s\S]{0,200}Version 2\.1"),
    ("GPL-3.0", r"GNU GENERAL PUBLIC LICENSE[\s\S]{0,200}Version 3"),
    ("GPL-2.0", r"GNU GENERAL PUBLIC LICENSE[\s\S]{0,200}Version 2"),
    ("Apache-2.0", r"Apache License[\s\S]{0,80}Version 2\.0"),
    ("MPL-2.0", r"Mozilla Public License Version 2\.0"),
    ("BSD-3-Clause", r"Redistribution and use in source and binary forms[\s\S]{0,600}neither the name"),
    ("BSD-2-Clause", r"Redistribution and use in source and binary forms"),
    ("ISC", r"Permission to use, copy, modify, and/or distribute this software"),
    ("Unlicense", r"This is free and unencumbered software released into the public domain"),
    ("CC0-1.0", r"CC0 1\.0 Universal"),
    ("Elastic-2.0", r"Elastic License 2\.0"),
    ("BUSL-1.1", r"Business Source License"),
    ("SSPL-1.0", r"Server Side Public License"),
    ("MIT", r"Permission is hereby granted, free of charge"),
)


def classify(text: str) -> str:
    head = text[:20000]
    for spdx, pat in PATTERNS:
        if re.search(pat, head, re.I):
            return spdx
    return "NOASSERTION"


def first_line(text: str) -> str:
    for line in text.splitlines():
        line = line.strip()
        if line:
            return line[:120]
    return ""


def clone_dirs() -> dict:
    out: dict = {}
    if INVENTORY.exists():
        try:
            data = json.loads(INVENTORY.read_text(encoding="utf-8"))
            for slug, meta in (data.get("by_slug") or {}).items():
                root, d = meta.get("root"), meta.get("dir")
                if root and d:
                    out[slug.lower()] = Path(root) / d
        except Exception:
            pass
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


def read_license(dirpath: Path) -> tuple[str, str, str]:
    """-> (spdx, source, detail)"""
    for name in CANDIDATES:
        f = dirpath / name
        if f.is_file():
            try:
                text = f.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue
            return classify(text), "file", f"{name}: {first_line(text)}"
    for name in CANDIDATES:
        try:
            proc = subprocess.run(["git", "-C", str(dirpath), "show", f"HEAD:{name}"],
                                  capture_output=True, text=True, timeout=60)
            if proc.returncode == 0 and proc.stdout.strip():
                text = proc.stdout
                return classify(text), "git-show", f"{name}: {first_line(text)}"
        except Exception:
            continue
    return "", "", ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    rows = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    mine = [r for r in rows if r.get("list_id") == "650c"]
    dirs = clone_dirs()
    check = json.loads((ROOT / "brain" / "data" / "empire_batch_650c_url_check.json")
                       .read_text(encoding="utf-8"))["rows"]
    api = {v["slug"].lower(): v.get("license", "") for v in check.values() if v.get("status") == "ok"}
    aliases = json.loads((ROOT / "brain" / "data" / "empire_batch_650c_aliases.json")
                         .read_text(encoding="utf-8"))["aliases"]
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

    print(f"rows: {len(mine)} | sources: {counts}")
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

    lines = ["", f"## Batch 650c — {datetime.now().strftime('%Y-%m-%d %H:%M')} "
                 f"({len(mine)} rows)", "",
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
