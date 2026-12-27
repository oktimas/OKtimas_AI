"""Resolve dead/renamed repos by searching inside their GitHub organisation.

For each row we know the owner from the user's URL; instead of guessing the repo
name globally we list that organisation's repositories (GitHub search API) and
pick the best match for the intended product (python/sdk/name keywords).

Run: python scripts/resolve_by_org.py [--programme B2|B3|both]
Writes brain/data/org_resolution.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
UA = {"User-Agent": "oktimas-org-resolver", "Accept": "application/vnd.github+json"}
OUT = ROOT / "brain" / "data" / "org_resolution.json"


def search(query: str) -> list:
    url = ("https://api.github.com/search/repositories?q=%s&per_page=10"
           % urllib.parse.quote(query))
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=25) as resp:
            return json.loads(resp.read().decode("utf-8")).get("items", [])
    except Exception:
        return []


def keywords_of(name: str) -> list:
    words = [w for w in re.split(r"[^a-z0-9]+", name.lower()) if len(w) > 2]
    drop = {"the", "for", "and", "with", "api", "sdk"}
    return [w for w in words if w not in drop][:3]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--programme", default="both", choices=["B2", "B3", "both"])
    args = ap.parse_args()
    from brain import programme_b2 as b2

    progs = ["B2", "B3"] if args.programme == "both" else [args.programme]
    dead = []
    for prog in progs:
        for row in b2.specs(prog):
            if row.get("duplicate_of"):
                continue
            if str(row.get("link_status")) in ("missing", "org_missing", "canonical_dead"):
                dead.append(row)
    out = {}
    for i, row in enumerate(dead, 1):
        slug = row["slug"]
        owner = slug.split("/")[0]
        repo = slug.split("/")[-1].strip("*")
        base_query = None
        # 1) inside the organisation, look for the product words
        words = keywords_of(repo if repo and repo != owner else row["name"])
        if words:
            base_query = "org:%s %s" % (owner, " ".join(words))
        items = search(base_query) if base_query else []
        if not items:
            items = search("org:%s" % owner)
        best, score = None, 0.0
        for it in items:
            if it.get("fork"):
                continue
            nm = str(it.get("name", "")).lower()
            hits = sum(1 for w in words if w in nm)
            s = hits * 3 + (2 if "python" in nm else 0) + min(3, (it.get("stargazers_count") or 0) ** 0.3)
            if s > score:
                best, score = it, s
        if best and score >= 3:
            out[slug] = {"canonical": best["full_name"].lower(),
                         "stars": best.get("stargazers_count"),
                         "license": (best.get("license") or {}).get("spdx_id"),
                         "query": base_query, "score": round(score, 2)}
        print("%-42s -> %s" % (slug, out.get(slug, {}).get("canonical", "none")), flush=True)
        time.sleep(6.5)
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print("resolved:", len(out), "/", len(dead))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
