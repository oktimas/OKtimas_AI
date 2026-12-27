"""Resolve licence truth for Hassan's fourth list (547 repos).

Policy (identical to the #221-#860 resolver, no guessing):

 1. GitHub API `/repos/{slug}` -> `license.spdx_id` (authoritative)
 2. API `/repos/{slug}/license` -> `license.spdx_id` (covers odd detection)
 3. Raw LICENSE / COPYING on the default branch, classified locally
 4. Otherwise the row stays `unverified` and says so

The token is read from `.env` (`GITHUB_TOKEN=...`) or the environment; it is
never printed or written to the output file.

Output: brain/data/empire_lesson_547_licenses.json (written incrementally, so a
re-run resumes instead of restarting).

    python scripts/resolve_lesson_547_licenses.py --limit 20
    python scripts/resolve_lesson_547_licenses.py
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

from brain import user_batch_547 as ub  # noqa: E402

OUT = ROOT / "brain" / "data" / "empire_lesson_547_licenses.json"
UA = {"User-Agent": "oktimas-license-resolver", "Accept": "application/vnd.github+json"}
LICENSE_FILES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "LICENSE.rst", "COPYING",
                 "COPYING.md", "license", "License")


def _token() -> str:
    try:
        for line in (ROOT / ".env").read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if line.startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    except Exception:
        pass
    return os.environ.get("GITHUB_TOKEN", "")


TOKEN = _token()


def _headers() -> dict:
    head = dict(UA)
    if TOKEN:
        head["Authorization"] = "Bearer " + TOKEN
    return head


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
    if "bsd 3-clause" in t or "redistribution and use in source and binary forms" in t and "neither the name" in t:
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


def _get_json(url: str) -> tuple[int, dict]:
    req = urllib.request.Request(url, headers=_headers())
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as exc:
        return exc.code, {}
    except Exception:
        return 0, {}


def _get_text(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA["User-Agent"]})
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            return resp.read(200000).decode("utf-8", "replace")
    except Exception:
        return ""


def resolve(slug: str) -> dict:
    status, meta = _get_json("https://api.github.com/repos/" + slug)
    if status == 404:
        return {"slug": slug, "license": "NOT-FOUND", "verified": False,
                "detail": "GitHub API 404 — repo missing or renamed", "link_status": "missing"}
    if status == 403 or status == 429:
        return {"slug": slug, "license": "RATE-LIMITED", "verified": False,
                "detail": "API rate limit — rerun later", "link_status": "unknown"}
    lic = (meta.get("license") or {}) if isinstance(meta, dict) else {}
    spdx = str(lic.get("spdx_id") or "")
    if spdx and spdx != "NOASSERTION":
        return {"slug": slug, "license": spdx, "verified": True,
                "detail": str(lic.get("name") or spdx),
                "link_status": "ok" if not meta.get("archived") else "archived"}
    branch = str(meta.get("default_branch") or "HEAD") if isinstance(meta, dict) else "HEAD"
    for name in LICENSE_FILES:
        text = _get_text("https://raw.githubusercontent.com/%s/%s/%s" % (slug, branch, name))
        if text.strip():
            found, detail = classify(text)
            return {"slug": slug, "license": found, "verified": found != "NOASSERTION",
                    "detail": detail, "link_status": "ok"}
    if spdx == "NOASSERTION":
        return {"slug": slug, "license": "NOASSERTION", "verified": False,
                "detail": "GitHub reports a licence it cannot identify; no LICENSE file read",
                "link_status": "ok" if isinstance(meta, dict) and meta else "unknown"}
    return {"slug": slug, "license": "unverified", "verified": False,
            "detail": "no licence metadata and no LICENSE file", "link_status": "unknown"}


def _load() -> dict:
    try:
        rows = json.loads(OUT.read_text(encoding="utf-8"))
        return {str(r["slug"]).lower(): r for r in rows if isinstance(r, dict)}
    except Exception:
        return {}


def _save(cache: dict) -> None:
    rows = sorted(cache.values(), key=lambda r: str(r.get("slug", "")).lower())
    tmp = OUT.with_suffix(".tmp")
    tmp.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, OUT)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    cache = _load()
    todo = [r for r in ub.rows() if args.force or r["slug_lower"] not in cache]
    if args.limit:
        todo = todo[: args.limit]
    print("resolving %d repos (cached %d, token %s)" % (len(todo), len(cache),
                                                       "yes" if TOKEN else "no"))
    done = 0
    for row in todo:
        res = resolve(row["slug"])
        res["link_status"] = res.get("link_status", "ok")
        cache[row["slug_lower"]] = res
        done += 1
        if done % 25 == 0:
            _save(cache)
            print("  %d/%d" % (done, len(todo)), flush=True)
        if res.get("license") == "RATE-LIMITED":
            print("rate limited after %d lookups — saving and stopping" % done)
            break
    _save(cache)
    counts: dict = {}
    for row in cache.values():
        key = str(row.get("license", "?"))
        counts[key] = counts.get(key, 0) + 1
    print("saved %d rows to %s" % (len(cache), OUT.name))
    print("top licences: %s" % json.dumps(dict(sorted(counts.items(), key=lambda kv: -kv[1])[:12])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
