#!/usr/bin/env python3
"""Strict re-resolution of the search aliases for list 650e.

The first search pass accepted a name match from a *different* owner
(`Skyvern-AI/workforce` -> `Esri/workforce-scripts`).  That is a guess, not
evidence, and the house rule is: an unverified guess is dropped, never
integrated.  This pass keeps only two defensible outcomes:

    same-owner      `q=<term> in:name user:<owner>` and the hit is in that owner
    owner-flagship  the row is a bare `<owner>/demo*` with no real term, so the
                    owner's most-starred repo is the product the row names

Everything else becomes `none` and is reported.  Deterministic (pass A) aliases
are untouched — they never leave the owner.

    python scripts/resolve_lesson_650e_aliases_strict.py [--dry-run]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

ALIAS_FILE = ROOT / "brain" / "data" / "empire_batch_650e_aliases.json"
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_650e.txt"
SEARCH = "https://api.github.com/search/repositories"


def _token() -> str:
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return os.environ.get("GITHUB_TOKEN", "").strip()


TOKEN = _token()
HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "oktimas-repo-sync",
    **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}),
}
_LAST = {"t": 0.0}
USED = {"n": 0}

GENERIC = {
    "demo", "demos", "example", "examples", "sample", "samples", "gallery",
    "site", "custom", "docs", "playground", "starter", "showcase", "quickstart",
    "tutorial", "cookbook", "app", "apps", "ui", "api", "template", "templates",
}


def search(q: str, per_page: int = 5) -> list:
    wait = 2.1 - (time.time() - _LAST["t"])
    if wait > 0:
        time.sleep(wait)
    _LAST["t"] = time.time()
    USED["n"] += 1
    url = SEARCH + "?" + urllib.parse.urlencode(
        {"q": q, "sort": "stars", "order": "desc", "per_page": per_page}
    )
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.load(resp).get("items", [])
    except urllib.error.HTTPError as exc:
        if exc.code in (403, 429):
            time.sleep(25)
            return search(q, per_page)
        return []
    except Exception:  # noqa: BLE001
        return []


def _entry(item: dict, method: str, listed: str) -> dict:
    return {
        "status": "alias",
        "slug": listed,
        "full_name": item["full_name"],
        "candidate": item["full_name"],
        "license": (item.get("license") or {}).get("spdx_id") or "NOASSERTION",
        "stars": int(item.get("stargazers_count") or 0),
        "size_kb": int(item.get("size") or 0),
        "archived": bool(item.get("archived")),
        "language": item.get("language") or "",
        "description": (item.get("description") or "")[:300],
        "method": method,
    }


def resolve(listed: str) -> dict:
    owner, _, name = listed.partition("/")
    terms = [t for t in name.replace("_", "-").split("-") if t and t not in GENERIC]
    term = "-".join(terms)

    if term:
        for it in search("%s in:name user:%s" % (term, owner)):
            full_owner = it["full_name"].split("/")[0]
            rname = it["full_name"].split("/")[-1].lower()
            if full_owner.lower() != owner.lower():
                continue
            if rname == term.lower() or rname.startswith(term.lower()):
                return _entry(it, "same-owner", listed)
        return {"status": "none", "slug": listed, "method": "same-owner"}

    # bare <owner>/demo* — the owner's flagship is what the row names
    items = search("user:%s" % owner, per_page=3)
    for it in items:
        if it["full_name"].split("/")[0].lower() != owner.lower():
            continue
        if int(it.get("stargazers_count") or 0) < 200:
            continue
        return _entry(it, "owner-flagship", listed)
    return {"status": "none", "slug": listed, "method": "owner-flagship"}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    payload = json.loads(ALIAS_FILE.read_text(encoding="utf-8"))
    rows = payload["rows"]
    targets = {k: v for k, v in rows.items() if v.get("method") == "search"}
    print("strict pass over %d search aliases" % len(targets))

    changed = kept = dropped = 0
    done = 0
    for num, row in sorted(targets.items(), key=lambda kv: int(kv[0])):
        listed = row["slug"]
        new = resolve(listed)
        done += 1
        if new["status"] == "alias":
            if new["full_name"].lower() != row.get("full_name", "").lower():
                changed += 1
            else:
                kept += 1
            rows[num] = new
        else:
            dropped += 1
            rows[num] = new
        if done % 20 == 0:
            print("  %d/%d (searches %d, changed %d, dropped %d)"
                  % (done, len(targets), USED["n"], changed, dropped), flush=True)

    payload["rows"] = rows
    payload["counts"] = {
        "alias": sum(1 for v in rows.values() if v["status"] == "alias"),
        "none": sum(1 for v in rows.values() if v["status"] == "none"),
    }
    payload["generated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    payload["strict_pass"] = {"changed": changed, "kept": kept, "dropped": dropped,
                              "searches": USED["n"]}
    print("strict: changed %d · kept %d · dropped %d · aliases %d · none %d"
          % (changed, kept, dropped, payload["counts"]["alias"], payload["counts"]["none"]))
    if args.dry_run:
        return 0
    ALIAS_FILE.write_text(json.dumps(payload, indent=1, ensure_ascii=False, sort_keys=True),
                          encoding="utf-8")
    print("wrote", ALIAS_FILE.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
