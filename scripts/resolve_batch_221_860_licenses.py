"""Resolve licence truth for the user batch #221-#860 (640 repos).

No guessing, no invention:
 1. GitHub API `/repos/{slug}` -> license.spdx_id (authoritative when available)
 2. Raw LICENSE / LICENSE.md / LICENSE.txt / COPYING on default|main|master
 3. README licence line (evidence only, marked as such)
 4. Otherwise the row stays `unverified` and is reported honestly.

A token is read from .env (GITHUB_TOKEN) when present so the 640 lookups do not
hit the 60/hour anonymous limit.  The token is never printed or written down.

Output: brain/data/empire_batch_221_860_licenses.json
"""
from __future__ import annotations

import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_221_860 as ub  # noqa: E402

OUT = ROOT / "brain" / "data" / "empire_batch_221_860_licenses.json"
UA = {"User-Agent": "oktimas-license-resolver", "Accept": "application/vnd.github+json"}
LICENSE_FILES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "LICENSE.rst", "COPYING",
                 "COPYING.md", "LICENSE-CODE", "license", "License")


def _token() -> str:
    env = ROOT / ".env"
    try:
        for line in env.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if line.startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    except Exception:
        pass
    import os
    return os.environ.get("GITHUB_TOKEN", "")


TOKEN = _token()


def _headers() -> dict:
    h = dict(UA)
    if TOKEN:
        h["Authorization"] = "Bearer " + TOKEN
    return h


def classify(text: str) -> tuple[str, str]:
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
        return ("BSD-3-Clause", "BSD 3-clause") if ("neither the name" in t) else ("BSD-2-Clause", "BSD 2-clause")
    if "isc license" in t or "permission to use, copy, modify, and/or distribute" in t:
        return "ISC", "ISC licence"
    if "the unlicense" in t:
        return "Unlicense", "The Unlicense"
    if "creative commons" in t or "cc by" in t:
        if "noncommercial" in t or "non-commercial" in t:
            return "CC-BY-NC-4.0", "Creative Commons non-commercial"
        return "CC-BY-4.0", "Creative Commons Attribution"
    if "elastic license" in t:
        return "Elastic-2.0", "Elastic License 2.0"
    if "nmap public source license" in t or "npsl" in t:
        return "NPSL", "Nmap Public Source License (restrictive)"
    if "business source license" in t:
        return "BUSL-1.1", "Business Source License"
    if "server side public license" in t:
        return "SSPL-1.0", "Server Side Public License"
    if "all rights reserved" in t and "redistribution" not in t:
        return "Custom/Other", "proprietary-style notice (restricted)"
    return "Custom/Other", "custom licence — needs manual review"


SPDX_MAP = {
    "MIT": "MIT", "APACHE-2.0": "Apache-2.0", "BSD-3-CLAUSE": "BSD-3-Clause",
    "BSD-2-CLAUSE": "BSD-2-Clause", "GPL-3.0": "GPL-3.0", "GPL-2.0": "GPL-2.0",
    "GPL-3.0-ONLY": "GPL-3.0", "GPL-2.0-ONLY": "GPL-2.0", "AGPL-3.0": "AGPL-3.0",
    "AGPL-3.0-ONLY": "AGPL-3.0", "LGPL-3.0": "LGPL-3.0", "LGPL-2.1": "LGPL-2.1",
    "MPL-2.0": "MPL-2.0", "CC0-1.0": "CC0-1.0", "CC-BY-4.0": "CC-BY-4.0",
    "CC-BY-SA-4.0": "CC-BY-SA-4.0", "CC-BY-NC-4.0": "CC-BY-NC-4.0",
    "UNLICENSE": "Unlicense", "ISC": "ISC", "0BSD": "0BSD",
    "BLUEOAK-1.0.0": "BlueOak-1.0.0", "EPL-2.0": "EPL-2.0",
    "NOASSERTION": "Custom/Other", "OTHER": "Custom/Other", "NONE": "NONE",
}


def api_repo(slug: str) -> dict | None:
    try:
        req = urllib.request.Request("https://api.github.com/repos/" + slug, headers=_headers())
        with urllib.request.urlopen(req, timeout=25) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None


def raw_license(slug: str, branches: list[str]) -> tuple[str, str] | None:
    for branch in branches:
        for fname in LICENSE_FILES:
            url = "https://raw.githubusercontent.com/%s/%s/%s" % (slug, branch, fname)
            try:
                req = urllib.request.Request(url, headers=UA)
                with urllib.request.urlopen(req, timeout=15) as resp:
                    text = resp.read(30000).decode("utf-8", "replace")
            except Exception:
                continue
            if len(text.strip()) < 30:
                continue
            label, detail = classify(text)
            return label, "%s (%s/%s)" % (detail, branch, fname)
    return None


LICENSE_NAME_HINTS = (
    ("Apache-2.0", ("apache",)), ("MIT", ("mit license", "mit licence", '"mit"')),
    ("BSD-3-Clause", ("bsd-3", "bsd 3", "new bsd")), ("GPL-3.0", ("gpl-3", "gplv3", "gpl v3")),
    ("AGPL-3.0", ("agpl",)), ("LGPL-3.0", ("lgpl",)), ("MPL-2.0", ("mpl-2", "mozilla public")),
)


def readme_license_evidence(slug: str) -> tuple[str, str] | None:
    for branch in ("main", "master"):
        url = "https://raw.githubusercontent.com/%s/%s/README.md" % (slug, branch)
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=15) as resp:
                text = resp.read(80000).decode("utf-8", "replace")
        except Exception:
            continue
        for m in re.finditer(r"(?im)^#{1,4}\s*licen[cs]e.*$", text):
            body = " ".join(s.strip() for s in text[m.start(): m.start() + 400].split("\n\n")[:2])
            low = body.lower()
            for label, needles in LICENSE_NAME_HINTS:
                if any(n in low for n in needles):
                    return label, "README evidence: " + body[:160]
        break
    return None


def main() -> int:
    rows = list(ub.rows())
    # the curated table also covers the 40 earlier approved extensions, which are
    # not in the #221-#860 list — resolve them too so no row stays unverified
    try:
        from brain import batch_221_860_specs as curated
        known = {r["slug"].lower() for r in rows}
        for slug in curated.curated_slugs():
            if slug.lower() in known:
                continue
            rows.append({"num": 0, "slug": slug, "name": slug.split("/")[-1],
                         "slug_lower": slug.lower(), "url": "https://github.com/" + slug,
                         "source": "curated extension"})
            known.add(slug.lower())
    except Exception as exc:  # noqa: BLE001
        print("curated extras unavailable: %s" % exc)
    # keep already-resolved records so a re-run does not throw work away
    previous = {}
    if OUT.exists():
        try:
            for rec in json.loads(OUT.read_text(encoding="utf-8")):
                if isinstance(rec, dict) and rec.get("slug"):
                    previous[rec["slug"].lower()] = rec
        except Exception:
            previous = {}
    pending = [r for r in rows
               if previous.get(r["slug"].lower(), {}).get("license", "unverified") in ("unverified",)]
    print("resolving %d licences (%d cached, token=%s)"
          % (len(pending), len(rows) - len(pending), "yes" if TOKEN else "no"), flush=True)
    out: list[dict] = [previous[r["slug"].lower()] for r in rows if r["slug"].lower() in previous]
    stats = {"api": 0, "raw": 0, "readme": 0, "none": 0}
    for i, row in enumerate(pending, 1):
        slug = row["slug"]
        record = {"num": row["num"], "slug": slug, "name": row["name"],
                  "license": "unverified", "license_detail": "", "license_verified": False,
                  "source": "none", "archived": None, "default_branch": None,
                  "exists": None, "repo_full_name": None}
        data = api_repo(slug)
        if data:
            record["exists"] = True
            record["archived"] = bool(data.get("archived"))
            record["default_branch"] = data.get("default_branch")
            record["repo_full_name"] = data.get("full_name")
            lic = data.get("license") or {}
            spdx = (lic.get("spdx_id") or "").upper()
            if spdx and spdx not in ("NOASSERTION", "NONE"):
                record["license"] = SPDX_MAP.get(spdx, spdx)
                record["license_detail"] = lic.get("name") or spdx
                record["license_verified"] = record["license"] not in ("Custom/Other",)
                record["source"] = "api"
                stats["api"] += 1
        elif data is None:
            record["exists"] = None  # network/404 unknown, resolved below
        if record["source"] == "none":
            branches = [b for b in (record["default_branch"], "main", "master") if b]
            found = raw_license(slug, list(dict.fromkeys(branches)))
            if found:
                record["license"], record["license_detail"] = found
                record["license_verified"] = record["license"] not in ("Custom/Other", "NONE")
                record["source"] = "raw"
                record["exists"] = True if record["exists"] is None else record["exists"]
                stats["raw"] += 1
            else:
                found = readme_license_evidence(slug)
                if found:
                    record["license"], record["license_detail"] = found
                    record["license_verified"] = False
                    record["license_detail"] = found[1] + " (evidence only)"
                    record["source"] = "readme"
                    stats["readme"] += 1
                else:
                    stats["none"] += 1
        out.append(record)
        if i % 20 == 0:
            print("  %d/%d %s" % (i, len(pending), stats), flush=True)
            tmp = OUT.with_suffix(".tmp")
            tmp.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
            tmp.replace(OUT)
        time.sleep(0.05)
    tmp = OUT.with_suffix(".tmp")
    tmp.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    tmp.replace(OUT)
    from collections import Counter
    print("done:", stats)
    print("licences:", Counter(r["license"] for r in out).most_common(20))
    print("not found:", [r["slug"] for r in out if r["license"] == "unverified"][:20])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())