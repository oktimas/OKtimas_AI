"""Link + licence truth for programme B2 (216 rows).

- HEAD each GitHub URL (404 = missing/renamed)
- read LICENSE / COPYING from main/master/develop and classify
- writes results back into brain/data/programme_b2_specs.json atomically

Run: python scripts/b2_truth.py [--limit N]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
SPECS = ROOT / "brain" / "data" / "programme_b2_specs.json"
SPECS_B3 = ROOT / "brain" / "data" / "programme_b3_specs.json"
UA = {"User-Agent": "oktimas-b2-truth"}
FILES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING", "LICENSE.rst", "license")


def link_status(slug: str) -> str:
    if slug.endswith("/*"):
        # organisation-only row: the user gave github.com/<org>, not a repo
        org = slug[:-2]
        try:
            req = urllib.request.Request("https://github.com/" + org, method="HEAD", headers=UA)
            with urllib.request.urlopen(req, timeout=15) as resp:
                return "org" if resp.status == 200 else "org_http:%s" % resp.status
        except urllib.error.HTTPError as exc:
            return "org_missing" if exc.code == 404 else "org_http:%s" % exc.code
        except Exception:
            return "org_error"
    try:
        req = urllib.request.Request("https://github.com/" + slug, method="HEAD", headers=UA)
        with urllib.request.urlopen(req, timeout=15) as resp:
            return "ok" if resp.status == 200 else "http:%s" % resp.status
    except urllib.error.HTTPError as exc:
        return "missing" if exc.code == 404 else "http:%s" % exc.code
    except Exception:
        return "error"


def classify(text: str) -> str:
    t = (text or "").lower()
    if not t.strip():
        return "NONE"
    if "apache license" in t and "2.0" in t:
        return "Apache-2.0"
    if "permission is hereby granted, free of charge" in t:
        return "MIT"
    if "gnu affero" in t:
        return "AGPL-3.0"
    if "gnu lesser general public license" in t:
        return "LGPL"
    if "gnu general public license" in t:
        return "GPL-3.0" if "version 3" in t else "GPL-2.0"
    if "mozilla public license" in t:
        return "MPL-2.0"
    if "redistribution and use in source and binary forms" in t:
        return "BSD-3-Clause" if "neither the name" in t else "BSD-2-Clause"
    if "creative commons" in t:
        return "CC"
    return "Other"


def license_of(slug: str) -> tuple[str, str]:
    if slug.endswith("/*"):
        return "org (no repo licence)", "organisation row"
    for branch in ("main", "master", "develop"):
        for name in FILES:
            url = "https://raw.githubusercontent.com/%s/%s/%s" % (slug, branch, name)
            try:
                req = urllib.request.Request(url, headers=UA)
                with urllib.request.urlopen(req, timeout=12) as resp:
                    text = resp.read(8000).decode("utf-8", "replace")
                if len(text.strip()) > 30:
                    return classify(text), "%s/%s" % (branch, name)
            except Exception:
                continue
    return "unverified", "not reachable"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--programme", default="B2", choices=["B2", "B3"])
    args = ap.parse_args()
    specs_path = SPECS if args.programme == "B2" else SPECS_B3
    rows = json.loads(specs_path.read_text(encoding="utf-8"))
    targets = [r for r in rows if not r.get("duplicate_of")][: args.limit or None]
    print("checking", len(targets), "active rows")
    for i, row in enumerate(targets, 1):
        slug = row["slug"]
        row["link_status"] = link_status(slug)
        lic, detail = license_of(slug)
        row["license"] = lic
        row["license_detail"] = detail
        if i % 20 == 0:
            tmp = specs_path.with_suffix(".json.tmp")
            tmp.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
            os.replace(tmp, specs_path)
            print("  %d/%d" % (i, len(targets)), flush=True)
        time.sleep(0.12)
    tmp = specs_path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, specs_path)
    from collections import Counter
    print("links:", Counter(r.get("link_status") for r in targets).most_common())
    print("licences:", Counter(r.get("license") for r in targets).most_common(12))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
