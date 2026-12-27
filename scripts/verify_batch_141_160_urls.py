#!/usr/bin/env python3
"""Verify Hassan's list #141-#160 against the live GitHub API.

Keeps the listed spelling untouched and records what GitHub actually says:

    slug            -> row slug exactly as pasted in the list file
    listed_status   -> API result for the listed slug (ok / not-found / ...)
    status          -> final resolved status (ok means a real repo was verified)
    full_name       -> canonical owner/repo GitHub returns
    resolution      -> direct | owner-typo-alias | renamed
    note            -> human explanation whenever resolution != direct
    license/size_kb/archived/default_branch/description/stars/topics

Row 141 (SpamScanner/mail-parser) is a 404 on GitHub; its real owner is
SpamScope/mail-parser.  That single alias is declared explicitly below and the
evidence for both the 404 and the resolved repo is saved — never hidden.

Run: python scripts/verify_batch_141_160_urls.py [--recheck]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import threading
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_141_160.txt"
OUT_FILE = ROOT / "brain" / "data" / "empire_batch_141_160_url_check.json"
API = "https://api.github.com/repos/"

# Explicit, auditable resolution for an owner typo in the pasted list.
# Keyed by listed slug (case-insensitive).
ALIASES = {
    "spamscanner/mail-parser": {
        "canonical": "SpamScope/mail-parser",
        "reason": ("SpamScanner/mail-parser returns 404; the real project owner is "
                   "SpamScope and SpamScope/mail-parser is an Apache-2.0 Python "
                   "email parsing library matching the list's mail-parser entry."),
    },
}


def _token() -> str:
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return os.environ.get("GITHUB_TOKEN", "").strip()


TOKEN = _token()
_LOCK = threading.Lock()
_REMAINING = {"n": None}


def _call(slug: str) -> dict:
    req = urllib.request.Request(
        API + slug,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "oktimas-repo-sync",
            **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}),
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.load(resp)
            with _LOCK:
                left = resp.headers.get("X-RateLimit-Remaining")
                if left is not None:
                    _REMAINING["n"] = int(left)
            lic = (data.get("license") or {}).get("spdx_id") or "NOASSERTION"
            return {
                "status": "ok",
                "full_name": data.get("full_name") or slug,
                "license": lic,
                "size_kb": int(data.get("size") or 0),
                "archived": bool(data.get("archived")),
                "default_branch": data.get("default_branch") or "main",
                "html_url": data.get("html_url") or f"https://github.com/{slug}",
                "description": (data.get("description") or "")[:240],
                "stars": int(data.get("stargazers_count") or 0),
                "topics": list(data.get("topics") or [])[:8],
            }
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return {"status": "not-found", "http": 404}
        if exc.code in (403, 429):
            return {"status": "rate-limited", "http": exc.code}
        return {"status": "error", "http": exc.code, "detail": str(exc)[:160]}
    except Exception as exc:  # noqa: BLE001 - network hiccups are recorded, not raised
        return {"status": "error", "detail": str(exc)[:160]}


def load_rows() -> list[tuple[int, str]]:
    rows = []
    for raw in LIST_FILE.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "|" not in line:
            continue
        num, slug = line.split("|", 1)
        rows.append((int(num.strip()), slug.strip()))
    return rows


def check_row(num: int, slug: str) -> dict:
    primary = _call(slug)
    rec = {
        "slug": slug,
        "listed_status": primary.get("status"),
        "status": primary.get("status"),
        "resolution": "direct",
        "note": "",
    }
    final = primary
    if primary.get("status") != "ok":
        alias = ALIASES.get(slug.lower())
        if alias:
            resolved = _call(alias["canonical"])
            rec["alias_target"] = alias["canonical"]
            rec["alias_reason"] = alias["reason"]
            rec["listed_http"] = primary.get("http") or primary.get("detail")
            rec["resolved_listed_status"] = resolved.get("status")
            if resolved.get("status") == "ok":
                final = resolved
                rec["status"] = "ok"
                rec["resolution"] = "owner-typo-alias"
                rec["note"] = alias["reason"]
                rec["full_name"] = resolved.get("full_name") or alias["canonical"]
                for k in ("license", "size_kb", "archived", "default_branch",
                          "html_url", "description", "stars", "topics"):
                    rec[k] = resolved.get(k)
                return rec
            rec["status"] = resolved.get("status")
            rec["resolution"] = "alias-failed"
            rec["note"] = "listed slug 404 and alias could not be verified"
            return rec
        rec["full_name"] = slug
        return rec

    rec["full_name"] = primary.get("full_name") or slug
    for k in ("license", "size_kb", "archived", "default_branch",
              "html_url", "description", "stars", "topics"):
        rec[k] = primary.get(k)
    if str(rec["full_name"]).lower() != slug.lower():
        rec["resolution"] = "renamed"
        rec["note"] = "GitHub reports canonical name %s" % rec["full_name"]
    return rec


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--recheck", action="store_true", help="ignore cached results")
    args = ap.parse_args()

    rows = load_rows()
    existing: dict = {}
    if OUT_FILE.exists() and not args.recheck:
        try:
            existing = json.loads(OUT_FILE.read_text(encoding="utf-8")).get("rows", {})
        except Exception:
            existing = {}
    pending = [(n, s) for n, s in rows
               if args.recheck or str(n) not in existing
               or existing[str(n)].get("status") in ("error", "rate-limited")]

    print(f"rows in list: {len(rows)} | cached: {len(existing)} | pending: {len(pending)}")
    results = dict(existing)
    with ThreadPoolExecutor(max_workers=4) as pool:
        for (num, _slug), rec in zip(pending, pool.map(lambda it: check_row(*it), pending)):
            results[str(num)] = rec

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "list_file": str(LIST_FILE.relative_to(ROOT)).replace("\\", "/"),
        "rate_limit_remaining": _REMAINING["n"],
        "rows": {k: results[k] for k in sorted(results, key=int)},
    }
    OUT_FILE.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")

    counts: dict[str, int] = {}
    for rec in payload["rows"].values():
        counts[rec.get("status", "?")] = counts.get(rec.get("status", "?"), 0) + 1
    print("status:", counts)
    for rec in payload["rows"].values():
        if rec.get("resolution") != "direct":
            print("  resolved:", rec["slug"], "->", rec.get("full_name"),
                  "| listed_status:", rec.get("listed_status"), "|", rec.get("resolution"))
    print("wrote", OUT_FILE)
    return 0 if all(r.get("status") == "ok" for r in payload["rows"].values()) else 1


if __name__ == "__main__":
    sys.exit(main())
