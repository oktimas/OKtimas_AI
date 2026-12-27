"""Resolve licence truth for every repo that is still `unverified`/`Other`/`CC`.

Strategy (no guessing):
1. GitHub API `/repos/{slug}` -> licence.spdx_id (authoritative when available).
2. Raw LICENSE / LICENSE.md / LICENSE.txt / COPYING on main|master|develop.
3. Classify the text into an SPDX-ish label + keep a short human detail.

Writes back `license`, `license_detail`, `license_verified` in the manifest.
Run: python scripts/resolve_empire_licenses.py [--all]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPECS = ROOT / "brain" / "data" / "empire_specs.json"
UA = {"User-Agent": "oktimas-license-resolver"}

LICENSE_FILES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "LICENSE.rst",
                 "COPYING", "COPYING.md", "LICENSE-CODE", "license", "License")

SPDX_MAP = {
    "MIT": "MIT", "APACHE-2.0": "Apache-2.0", "BSD-3-CLAUSE": "BSD-3-Clause",
    "BSD-2-CLAUSE": "BSD-2-Clause", "GPL-3.0": "GPL-3.0", "GPL-2.0": "GPL-2.0",
    "AGPL-3.0": "AGPL-3.0", "LGPL-3.0": "LGPL-3.0", "MPL-2.0": "MPL-2.0",
    "CC0-1.0": "CC0-1.0", "CC-BY-4.0": "CC-BY-4.0", "CC-BY-SA-4.0": "CC-BY-SA-4.0",
    "CC-BY-NC-4.0": "CC-BY-NC-4.0", "UNLICENSE": "Unlicense",
    "NOASSERTION": "Custom/Other", "OTHER": "Custom/Other", "NONE": "NONE",
}


def classify(text: str) -> tuple[str, str]:
    """Return (label, detail) from licence text — conservative, no invention."""
    t = (text or "").lower()
    if not t.strip():
        return "NONE", "no licence text found"
    if "apache license" in t and "2.0" in t:
        return "Apache-2.0", "Apache License 2.0"
    if "permission is hereby granted, free of charge" in t:
        return "MIT", "MIT-style permissive grant"
    if "gnu affero general public license" in t:
        return "AGPL-3.0", "GNU Affero GPL v3"
    if "gnu lesser general public license" in t:
        return "LGPL-3.0", "GNU Lesser GPL v3"
    if "gnu general public license" in t:
        return ("GPL-3.0", "GNU GPL v3") if "version 3" in t else ("GPL-2.0", "GNU GPL v2")
    if "mozilla public license" in t:
        return "MPL-2.0", "Mozilla Public License 2.0"
    if "redistribution and use in source and binary forms" in t:
        if "neither the name" in t or "3." in t:
            return "BSD-3-Clause", "BSD 3-clause"
        return "BSD-2-Clause", "BSD 2-clause"
    if "creative commons" in t or "cc by" in t:
        if "noncommercial" in t or "non-commercial" in t or "nc" in t:
            return "CC-BY-NC-4.0", "Creative Commons non-commercial"
        if "attribution" in t:
            return "CC-BY-4.0", "Creative Commons Attribution"
        return "CC", "Creative Commons (unspecified variant)"
    if "tencent" in t:
        return "Custom/Other", "Tencent open-source licence (custom terms)"
    if "elastic license" in t:
        return "Elastic-2.0", "Elastic License 2.0"
    if "all rights reserved" in t and "redistribution" not in t:
        return "Custom/Other", "proprietary-style notice (restricted)"
    return "Custom/Other", "custom licence — needs manual review"


def _atomic_write(path: Path, rows: list) -> None:
    """Torn-write safe: temp file + os.replace (concurrent sessions safe)."""
    import os
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def api_license(slug: str) -> tuple[str, str] | None:
    try:
        req = urllib.request.Request("https://api.github.com/repos/" + slug, headers=UA)
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None
    lic = data.get("license") or {}
    spdx = (lic.get("spdx_id") or "").upper()
    name = lic.get("name") or ""
    if not spdx or spdx == "NOASSERTION":
        return None
    return SPDX_MAP.get(spdx, spdx), name or spdx


def raw_license(slug: str) -> tuple[str, str] | None:
    for branch in ("main", "master", "develop"):
        for fname in LICENSE_FILES:
            url = "https://raw.githubusercontent.com/%s/%s/%s" % (slug, branch, fname)
            try:
                req = urllib.request.Request(url, headers=UA)
                with urllib.request.urlopen(req, timeout=15) as resp:
                    text = resp.read(20000).decode("utf-8", "replace")
            except Exception:
                continue
            if len(text.strip()) < 30:
                continue
            label, detail = classify(text)
            return label, "%s (%s/%s)" % (detail, branch, fname)
    return None


def readme_license_evidence(slug: str) -> tuple[str, str] | None:
    """Last resort: quote the licence line from README (evidence, not proof)."""
    for branch in ("main", "master"):
        for fname in ("README.md", "README.rst", "readme.md"):
            url = "https://raw.githubusercontent.com/%s/%s/%s" % (slug, branch, fname)
            try:
                req = urllib.request.Request(url, headers=UA)
                with urllib.request.urlopen(req, timeout=15) as resp:
                    text = resp.read(60000).decode("utf-8", "replace")
            except Exception:
                continue
            for m in re.finditer(r"(?im)^#{1,4}\s*licen[cs]e.*$", text):
                snippet = text[m.start(): m.start() + 400].split("\n\n")
                body = " ".join(s.strip() for s in snippet[:2])[:200]
                for name in ("Apache-2.0", "Apache 2.0", "MIT", "BSD-3", "GPL-3",
                             "AGPL", "CC-BY-NC", "CC BY-NC", "CC-BY-4.0", "CC BY 4.0",
                             "Llama", "Gemma", "non-commercial"):
                    if name.lower() in body.lower():
                        label = {"Apache 2.0": "Apache-2.0", "Apache-2.0": "Apache-2.0",
                                 "MIT": "MIT", "BSD-3": "BSD-3-Clause", "GPL-3": "GPL-3.0",
                                 "AGPL": "AGPL-3.0", "CC-BY-NC": "CC-BY-NC-4.0",
                                 "CC BY-NC": "CC-BY-NC-4.0", "CC-BY-4.0": "CC-BY-4.0",
                                 "CC BY 4.0": "CC-BY-4.0", "Llama": "Custom/Other",
                                 "Gemma": "Custom/Other", "non-commercial": "Custom/Other"}[name]
                        return label, "README says: " + body[:160]
            break
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args()
    rows = json.loads(SPECS.read_text(encoding="utf-8"))
    targets = rows if args.all else [r for r in rows
                                     if r["license"] in ("unverified", "Other", "CC", "NONE")]
    print("resolving %d licences" % len(targets))
    changed = 0
    unresolved = []
    for i, row in enumerate(targets, 1):
        found = api_license(row["slug"]) or raw_license(row["slug"]) or readme_license_evidence(row["slug"])
        if found:
            label, detail = found
            if label != row["license"] or not row.get("license_verified"):
                changed += 1
            row["license"] = label
            row["license_detail"] = detail
            row["license_verified"] = label not in ("Custom/Other", "NONE")
            if label in ("Custom/Other", "NONE"):
                unresolved.append((row["slug"], label, detail))
        else:
            row["license_verified"] = False
            row.setdefault("license_detail", "no licence file reachable")
            unresolved.append((row["slug"], row["license"], "fetch failed"))
        if i % 10 == 0:
            _atomic_write(SPECS, rows)
            print("  %d/%d" % (i, len(targets)), flush=True)
        time.sleep(0.15)
    _atomic_write(SPECS, rows)
    from collections import Counter
    print("changed:", changed, "| verified:", sum(1 for r in rows if r.get("license_verified")))
    print(Counter(r["license"] for r in rows).most_common(15))
    for slug, label, detail in unresolved[:25]:
        print("  UNRESOLVED %-42s %-14s %s" % (slug[:42], label, detail[:50]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
