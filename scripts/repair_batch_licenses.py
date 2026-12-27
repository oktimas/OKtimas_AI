"""Repair the licence JSON (dedupe) and probe the rows that stayed unresolved.

Two honest jobs:
 1. dedupe — a re-run of the resolver can append a slug twice; keep the record
    with the most information (a resolved licence beats `unverified`).
 2. probe — for slugs still `unverified`, ask the GitHub API for the repo metadata
    and list the root tree so a non-standard licence file
    (LICENSE-BSD-3-Clause, COPYING.txt, LICENSE.rst…) can still be classified.
    If the repository genuinely does not exist under that name, that is recorded
    as `repo_not_found` — never guessed.

Run: python scripts/repair_batch_licenses.py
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

OUT = ROOT / "brain" / "data" / "empire_batch_221_860_licenses.json"
UA = {"User-Agent": "oktimas-license-repair", "Accept": "application/vnd.github+json"}


def _token() -> str:
    try:
        for line in (ROOT / ".env").read_text(encoding="utf-8", errors="replace").splitlines():
            if line.strip().startswith("GITHUB_TOKEN="):
                return line.strip().split("=", 1)[1].strip().strip('"').strip("'")
    except Exception:
        pass
    return ""


TOKEN = _token()


def _fetch(url: str, timeout: int = 25):
    """Return the body bytes, or an int HTTP status when the request failed."""
    headers = dict(UA)
    if TOKEN:
        headers["Authorization"] = "Bearer " + TOKEN
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read()          # read inside the context: the body is closed after
    except urllib.error.HTTPError as exc:
        return exc.code
    except Exception:
        return None


def api_json(url: str):
    body = _fetch(url)
    if isinstance(body, (bytes, bytearray)):
        try:
            return json.loads(bytes(body).decode("utf-8"))
        except Exception:
            return None
    return None


def api_status(url: str):
    body = _fetch(url)
    if isinstance(body, int):
        return body
    return 200 if body is not None else None


from scripts.resolve_batch_221_860_licenses import classify  # noqa: E402


SPDX_MAP = {
    "MIT": "MIT", "APACHE-2.0": "Apache-2.0", "BSD-3-CLAUSE": "BSD-3-Clause",
    "BSD-2-CLAUSE": "BSD-2-Clause", "GPL-3.0": "GPL-3.0", "GPL-2.0": "GPL-2.0",
    "AGPL-3.0": "AGPL-3.0", "LGPL-3.0": "LGPL-3.0", "LGPL-2.1": "LGPL-2.1",
    "MPL-2.0": "MPL-2.0", "CC0-1.0": "CC0-1.0", "CC-BY-4.0": "CC-BY-4.0",
    "UNLICENSE": "Unlicense", "ISC": "ISC", "ZLIB": "Zlib", "EPL-2.0": "EPL-2.0",
    "BUSL-1.1": "BUSL-1.1", "ELASTIC-2.0": "Elastic-2.0",
}


def licence_score(record: dict) -> int:
    score = 0
    if record.get("license") not in (None, "", "unverified"):
        score += 4
    if record.get("license_verified"):
        score += 2
    if record.get("exists"):
        score += 1
    if record.get("license_detail"):
        score += 1
    return score


def dedupe(rows: list) -> tuple[list, int]:
    best: dict = {}
    for record in rows:
        if not isinstance(record, dict) or not record.get("slug"):
            continue
        key = str(record["slug"]).lower()
        if key not in best or licence_score(record) > licence_score(best[key]):
            best[key] = record
    merged = sorted(best.values(), key=lambda r: (r.get("num") or 0, str(r.get("slug"))))
    return merged, len(rows) - len(merged)


def probe(record: dict) -> dict:
    """One deeper attempt at a licence for a single repo."""
    slug = record["slug"]
    meta = api_json("https://api.github.com/repos/" + slug)
    if not isinstance(meta, dict):
        status = api_status("https://api.github.com/repos/" + slug)
        record["probe_status"] = status
        if status == 404:
            record["license_detail"] = "repository not found under this name (404)"
            record["repo_not_found"] = True
        else:
            record["license_detail"] = "API unavailable (HTTP %s)" % status
        return record
    record["exists"] = True
    record["archived"] = bool(meta.get("archived"))
    record["default_branch"] = meta.get("default_branch")
    record["repo_full_name"] = meta.get("full_name")
    if meta.get("full_name") and str(meta["full_name"]).lower() != slug.lower():
        record["moved_to"] = meta["full_name"]
    lic = meta.get("license") or {}
    spdx = (lic.get("spdx_id") or "").upper()
    if spdx and spdx not in ("NOASSERTION", "NONE"):
        record["license"] = SPDX_MAP.get(spdx, spdx)
        record["license_detail"] = lic.get("name") or spdx
        record["license_verified"] = record["license"] not in ("Custom/Other",)
        record["source"] = "api-v2"
        return record
    branch = record.get("default_branch") or "main"
    listing = api_json("https://api.github.com/repos/%s/contents?ref=%s" % (slug, branch))
    candidates = []
    if isinstance(listing, list):
        for item in listing:
            name = str(item.get("name", ""))
            if re.search(r"(?i)^(licen[cs]e|copying|unlicense|notice)[-._a-z0-9]*$", name):
                candidates.append((name, item.get("download_url")))
    for name, url in candidates:
        if not url:
            continue
        body = _fetch(url, timeout=20)
        if not isinstance(body, (bytes, bytearray)):
            continue
        text = bytes(body).decode("utf-8", "replace")
        if len(text.strip()) < 30:
            continue
        label, detail = classify(text)
        record["license"] = label
        record["license_detail"] = "%s (%s/%s)" % (detail, branch, name)
        record["license_verified"] = label not in ("Custom/Other", "NONE")
        record["source"] = "raw-v2"
        return record
    record["license_detail"] = ("no licence file found in the repository root "
                                "(checked %d candidate file(s))" % len(candidates))
    return record


def main() -> int:
    rows = json.loads(OUT.read_text(encoding="utf-8"))
    merged, removed = dedupe(rows)
    print("dedupe: %d -> %d (removed %d duplicate record(s))" % (len(rows), len(merged), removed))
    pending = [r for r in merged if r.get("license") in (None, "", "unverified")]
    print("probing %d unresolved repo(s)" % len(pending))
    fixed = 0
    for record in pending:
        before = record.get("license")
        probe(record)
        if record.get("license") not in (None, "", "unverified"):
            fixed += 1
        print("  %-45s %-14s %s" % (record["slug"][:45], record.get("license"),
                                    str(record.get("license_detail"))[:60]))
        time.sleep(0.1)
    tmp = OUT.with_suffix(".tmp")
    tmp.write_text(json.dumps(merged, indent=1, ensure_ascii=False), encoding="utf-8")
    tmp.replace(OUT)
    from collections import Counter
    print("resolved now: %d | still unverified: %d" % (fixed, len(pending) - fixed))
    print("licences:", Counter(r.get("license") for r in merged).most_common(25))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())