"""Fill the remaining 650-list licence rows — tiny, stdlib only.

`scripts/resolve_lesson_650_licenses.py` already classified all 650 rows from the
GitHub metadata (branches 1–3 of the licence policy).  This script only fills the
rows that appeared *after* the URL repair, using exactly the same policy:

 1. GitHub metadata already in `empire_lesson_650_github.json` (authoritative);
 2. otherwise the raw LICENSE / COPYING file of the default branch, classified
    locally (same rules as `scripts/resolve_lesson_547_licenses.py`);
 3. otherwise `unverified` — never guessed.

It imports nothing from `brain` on purpose: it has to run on a machine with very
little free RAM right after a big test run.

    python scripts/fill_lesson_650_licenses.py
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIST = ROOT / "brain" / "data" / "empire_user_list_650.txt"
LIC = ROOT / "brain" / "data" / "empire_lesson_650_licenses.json"
GH = ROOT / "brain" / "data" / "empire_lesson_650_github.json"

LICENSE_FILES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "LICENSE.rst", "COPYING",
                 "COPYING.md", "license", "License")


def _token() -> str:
    token = (os.environ.get("GITHUB_TOKEN") or "").strip()
    if token:
        return token
    try:
        for line in (ROOT / ".env").read_text(encoding="utf-8", errors="replace").splitlines():
            if line.strip().startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    except Exception:
        pass
    return ""


TOKEN = _token()
HEAD = {"User-Agent": "oktimas-license-fill", "Accept": "application/vnd.github+json"}
if TOKEN:
    HEAD["Authorization"] = "Bearer " + TOKEN


def classify(text: str) -> tuple[str, str]:
    """Map licence text to (spdx-ish, detail) without inventing a licence."""
    t = (text or "").lower()
    if not t.strip():
        return "unverified", ""
    if "gnu affero general public license" in t:
        return ("AGPL-3.0", "GNU Affero GPL v3") if "version 3" in t else ("AGPL", "GNU Affero GPL")
    if "gnu lesser general public license" in t:
        return ("LGPL-3.0", "GNU Lesser GPL v3") if "version 3" in t else ("LGPL-2.1", "GNU Lesser GPL")
    if "gnu general public license" in t:
        return ("GPL-3.0", "GNU GPL v3") if "version 3" in t else ("GPL-2.0", "GNU GPL v2")
    if "apache license" in t and "2.0" in t:
        return "Apache-2.0", "Apache License 2.0"
    if "mozilla public license" in t and "2.0" in t:
        return "MPL-2.0", "Mozilla Public License 2.0"
    if "mit license" in t or re.search(r"permission is hereby granted, free of charge", t):
        return "MIT", "MIT License"
    if "bsd 3-clause" in t or ("redistribution and use in source and binary forms" in t
                               and "neither the name" in t):
        return "BSD-3-Clause", "BSD 3-Clause"
    if "bsd 2-clause" in t or "redistribution and use in source and binary forms" in t:
        return "BSD-2-Clause", "BSD 2-Clause"
    if "creative commons attribution-sharealike 4.0" in t:
        return "CC-BY-SA-4.0", "Creative Commons BY-SA 4.0"
    if "creative commons attribution 4.0" in t:
        return "CC-BY-4.0", "Creative Commons BY 4.0"
    if "cc0 1.0" in t or "creative commons zero" in t:
        return "CC0-1.0", "Creative Commons Zero 1.0"
    if "unlicense" in t:
        return "Unlicense", "The Unlicense"
    if "boost software license" in t:
        return "BSL-1.0", "Boost Software License 1.0"
    if "eclipse public license" in t:
        return "EPL-2.0", "Eclipse Public License"
    return "NOASSERTION", text.strip().splitlines()[0][:120]


def _get_text(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "oktimas-license-fill"})
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            return resp.read(200000).decode("utf-8", "replace")
    except Exception:
        return ""


def _parse_list() -> list:
    rows = []
    for line in LIST.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) < 2:
            continue
        num = int(parts[0])
        slug = parts[1]
        flag = parts[2].lower() if len(parts) > 2 else ""
        if not slug or slug == "-" or flag == "x":
            continue
        rows.append({"num": num, "slug": slug, "flag": flag})
    return rows


def main() -> int:
    lic = json.loads(LIC.read_text(encoding="utf-8"))
    cache = {str(r.get("slug", "")).lower(): r for r in lic if isinstance(r, dict)}
    gh = {str(k).lower(): v for k, v in
          json.loads(GH.read_text(encoding="utf-8")).items()}
    added = 0
    for row in _parse_list():
        key = row["slug"].lower()
        if key in cache:
            continue
        meta = gh.get(key, {})
        status = int(meta.get("status") or 0)
        if status == 200 and str(meta.get("license", "")) not in ("", "NOASSERTION"):
            entry = {"slug": row["slug"], "license": meta["license"], "verified": True,
                     "detail": str(meta.get("license_name") or meta["license"]),
                     "link_status": "archived" if meta.get("archived") else "ok"}
        elif status and status != 200:
            entry = {"slug": row["slug"], "license": "NOT-FOUND", "verified": False,
                     "detail": "GitHub API status %s — no public repository" % status,
                     "link_status": "missing"}
        else:
            branch = str(meta.get("default_branch") or "HEAD")
            entry = None
            for name in LICENSE_FILES:
                text = _get_text("https://raw.githubusercontent.com/%s/%s/%s" % (
                    row["slug"], branch, name))
                if text.strip():
                    found, detail = classify(text)
                    entry = {"slug": row["slug"], "license": found,
                             "verified": found != "NOASSERTION",
                             "detail": detail, "link_status": "ok"}
                    break
            if entry is None:
                entry = {"slug": row["slug"], "license": "unverified", "verified": False,
                         "detail": "no licence metadata and no LICENSE file",
                         "link_status": "ok" if status == 200 else "unknown"}
            time.sleep(0.2)
        entry["num"] = row["num"]
        entry["flag"] = row["flag"]
        cache[key] = entry
        added += 1
    rows = sorted(cache.values(), key=lambda r: str(r.get("slug", "")).lower())
    tmp = LIC.with_suffix(".tmp")
    tmp.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, LIC)
    counts: dict = {}
    for row in rows:
        counts[str(row.get("license"))] = counts.get(str(row.get("license")), 0) + 1
    print("filled %d rows · licence file now %d rows" % (added, len(rows)))
    print(json.dumps(dict(sorted(counts.items(), key=lambda kv: -kv[1]))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
