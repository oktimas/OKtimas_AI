"""Verify the canonical candidates found for dead B2 links.

For every B2 row with a `canonical_slug`, check that URL and its licence, then
record `link_status: live_canonical` (or `canonical_dead`).  Integration status is
untouched: the tool already exists, this fixes the *identity* the user's list got
wrong.

Run: python scripts/apply_canonical_links.py [--limit N]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
SPECS = ROOT / "brain" / "data" / "programme_b2_specs.json"
SPECS_B3 = ROOT / "brain" / "data" / "programme_b3_specs.json"
UA = {"User-Agent": "oktimas-canonical-check"}
FILES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING", "LICENSE.rst")


def live(slug: str) -> str:
    try:
        req = urllib.request.Request("https://github.com/" + slug, method="HEAD", headers=UA)
        with urllib.request.urlopen(req, timeout=15) as resp:
            return "live" if resp.status == 200 else "http:%s" % resp.status
    except urllib.error.HTTPError as exc:
        return "dead" if exc.code == 404 else "http:%s" % exc.code
    except Exception:
        return "error"


def licence(slug: str) -> str:
    for branch in ("main", "master"):
        for name in FILES:
            url = "https://raw.githubusercontent.com/%s/%s/%s" % (slug, branch, name)
            try:
                req = urllib.request.Request(url, headers=UA)
                with urllib.request.urlopen(req, timeout=12) as resp:
                    text = resp.read(6000).decode("utf-8", "replace")
            except Exception:
                continue
            if len(text.strip()) < 30:
                continue
            t = text.lower()
            if "apache license" in t and "2.0" in t:
                return "Apache-2.0"
            if "permission is hereby granted, free of charge" in t:
                return "MIT"
            if "gnu affero" in t:
                return "AGPL-3.0"
            if "gnu general public license" in t:
                return "GPL-3.0" if "version 3" in t else "GPL-2.0"
            if "redistribution and use in source and binary forms" in t:
                return "BSD-3-Clause" if "neither the name" in t else "BSD-2-Clause"
            if "creative commons" in t:
                return "CC"
            return "Other"
    return "unverified"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--programme", default="B2", choices=["B2", "B3"])
    args = ap.parse_args()
    specs_path = SPECS if args.programme == "B2" else SPECS_B3
    rows = json.loads(specs_path.read_text(encoding="utf-8"))
    targets = [r for r in rows if r.get("canonical_slug")][: args.limit or None]
    print("checking", len(targets), "canonical candidates")
    ok = bad = 0
    for i, row in enumerate(targets, 1):
        slug = row["canonical_slug"]
        status = live(slug)
        row["canonical_link"] = status
        if status == "live":
            ok += 1
            row["link_status"] = "live_canonical"
            row["canonical_license_verified"] = licence(slug)
        else:
            bad += 1
            row["link_status"] = "canonical_dead"
        if i % 10 == 0:
            tmp = specs_path.with_suffix(".json.tmp")
            tmp.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
            os.replace(tmp, specs_path)
            print("  %d/%d" % (i, len(targets)), flush=True)
        time.sleep(0.1)
    tmp = specs_path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, specs_path)
    print("canonical live:", ok, "| dead:", bad)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
