# -*- coding: utf-8 -*-
"""Resolve broken/unverified URLs — "check karo" wali entries.

Kaam:
  * data/galaxy/meta.json me jo entries 404 hain (ya non-API host par hain),
    unke liye GitHub search API se canonical repo dhoondta hai.
  * Match hone par `data/galaxy/url_fixes.json` me fix likhta hai
    (id -> {url, owner, repo, confidence, why}).
  * manifest loader `url_fixes.json` apply karta hai — chunks chhue bina.

Usage:
    python -m scripts.galaxy.resolve_urls            # 404 + unresolved handle karo
    python -m scripts.galaxy.resolve_urls --only 18 78
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

DATA = os.path.join(BASE, "data", "galaxy")
META_PATH = os.path.join(DATA, "meta.json")
FIXES_PATH = os.path.join(DATA, "url_fixes.json")
UA = "OKTIMAS-Galaxy/1.0"


def _token() -> str:
    tok = os.environ.get("GITHUB_TOKEN", "").strip()
    if tok:
        return tok
    with open(os.path.join(BASE, ".env"), encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if line.startswith("GITHUB_TOKEN"):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


TOKEN = _token()


def _api(url: str) -> dict | None:
    req = urllib.request.Request(url, headers={
        "User-Agent": UA, "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {TOKEN}", "X-GitHub-Api-Version": "2022-11-28"})
    try:
        with urllib.request.urlopen(req, timeout=40) as resp:
            return json.loads(resp.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as exc:
        if exc.code in (403, 429):
            time.sleep(20)
        return None
    except Exception:  # noqa: BLE001
        return None


def _search(name: str) -> list[dict]:
    q = f"{name} in:name"
    data = _api("https://api.github.com/search/repositories?q="
                + urllib.parse.quote(q) + "&sort=stars&order=desc&per_page=5")
    return (data or {}).get("items") or []


def _score(entry: dict, item: dict) -> float:
    """Naam/owner match ka simple score (0..1)."""
    want_name = re.sub(r"[^a-z0-9]", "", (entry["name"] or "").lower())
    got_name = re.sub(r"[^a-z0-9]", "", (item.get("name") or "").lower())
    got_full = re.sub(r"[^a-z0-9]", "", (item.get("full_name") or "").lower())
    score = 0.0
    if want_name and want_name == got_name:
        score += 0.6
    elif want_name and want_name in got_name:
        score += 0.35
    if entry.get("owner") and entry["owner"].lower() in got_full:
        score += 0.3
    if item.get("stargazers_count", 0) > 50:
        score += 0.05
    return round(score, 2)


def main(argv: list[str]) -> int:
    from scripts.galaxy import manifest as mf

    rows = mf.load_entries()
    meta = json.load(open(META_PATH, encoding="utf-8")) if os.path.isfile(META_PATH) else {}
    fixes = json.load(open(FIXES_PATH, encoding="utf-8")) if os.path.isfile(FIXES_PATH) else {}

    only = None
    if "--only" in argv:
        only = {int(x) for x in argv[argv.index("--only") + 1:] if x.isdigit()}

    targets = []
    for r in rows:
        if r["kind"] != "repo":
            continue
        m = meta.get(str(r["id"])) or {}
        broken = m.get("http_status") in (404, 451, 0) or not m.get("full_name")
        if broken or "check" in r["flags"] or "unresolved" in r["flags"]:
            targets.append(r)
    if only:
        targets = [r for r in targets if r["id"] in only]
    print(f"targets: {len(targets)} (broken/unresolved/check)", flush=True)

    resolved = 0
    for r in targets:
        if str(r["id"]) in fixes:
            continue
        hits = _search(r["name"])
        if not hits:
            fixes[str(r["id"])] = {"status": "not-found", "tried": r["name"],
                                   "url": r["url"], "ts": time.strftime("%Y-%m-%d")}
            continue
        best = max(hits, key=lambda it: _score(r, it))
        sc = _score(r, best)
        if sc >= 0.6:
            fixes[str(r["id"])] = {
                "status": "fixed", "url": best["html_url"],
                "owner": (best.get("owner") or {}).get("login") or "",
                "repo": best.get("name") or "",
                "confidence": sc, "stars": best.get("stargazers_count", 0),
                "why": f"exact name match, old url {r['url']}",
                "ts": time.strftime("%Y-%m-%d"),
            }
            resolved += 1
            print(f"  #{r['id']} {r['name']}: {r['url']} -> {best['html_url']} (score {sc})", flush=True)
        else:
            fixes[str(r["id"])] = {"status": "uncertain", "url": r["url"],
                                   "candidates": [h["html_url"] for h in hits[:3]],
                                   "confidence": sc, "ts": time.strftime("%Y-%m-%d")}
            print(f"  #{r['id']} {r['name']}: uncertain (best {sc}) {best['html_url']}", flush=True)
        time.sleep(1.5)  # search API rate limit

    os.makedirs(DATA, exist_ok=True)
    with open(FIXES_PATH, "w", encoding="utf-8") as fh:
        json.dump(fixes, fh, indent=1, ensure_ascii=False)
    fixed = sum(1 for v in fixes.values() if v.get("status") == "fixed")
    print(f"\nresolved this run: {resolved} | total fixed: {fixed} | wrote {FIXES_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
