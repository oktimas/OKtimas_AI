"""Fetch GitHub descriptions/languages/topics for the programme-B4 gap repos.

Uses the GITHUB_TOKEN from `.env` (never printed) and the GraphQL API with
aliases so one request covers 50 repositories.  Result is cached in
brain/data/_b4_descriptions.json.
"""
from __future__ import annotations

import json
import re
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "brain" / "data" / "_b4_descriptions.json"
GQL = "https://api.github.com/graphql"


def token() -> str:
    env = ROOT / ".env"
    try:
        text = env.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return ""
    m = re.search(r"^GITHUB_TOKEN\s*=\s*[\"']?([^\s\"'#]+)", text, re.M)
    return m.group(1) if m else ""


def fetch(slugs: list, tok: str) -> dict:
    out = {}
    for start in range(0, len(slugs), 50):
        chunk = slugs[start:start + 50]
        parts = []
        for i, slug in enumerate(chunk):
            owner, repo = slug.split("/", 1)
            parts.append(
                'r%d: repository(owner: "%s", name: "%s") { nameWithOwner description '
                'primaryLanguage { name } stargazerCount repositoryTopics(first: 8) { nodes '
                '{ topic { name } } } licenseInfo { spdxId } isArchived }' % (i, owner, repo))
        query = "{ " + " ".join(parts) + " }"
        body = json.dumps({"query": query}).encode("utf-8")
        req = urllib.request.Request(GQL, data=body, headers={
            "Authorization": "bearer " + tok, "Content-Type": "application/json",
            "User-Agent": "oktimas-b4-desc"})
        try:
            with urllib.request.urlopen(req, timeout=40) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except Exception as exc:  # noqa: BLE001
            print("chunk %d failed: %s" % (start, type(exc).__name__), flush=True)
            time.sleep(3)
            continue
        rows = data.get("data") or {}
        for i, slug in enumerate(chunk):
            r = rows.get("r%d" % i)
            if not r:
                out[slug] = {}
                continue
            out[slug] = {
                "desc": (r.get("description") or "")[:300],
                "lang": ((r.get("primaryLanguage") or {}).get("name") or ""),
                "stars": r.get("stargazerCount") or 0,
                "topics": [n["topic"]["name"] for n in (r.get("repositoryTopics") or {}).get("nodes", [])
                           if n and n.get("topic")],
                "license": ((r.get("licenseInfo") or {}).get("spdxId") or ""),
                "archived": bool(r.get("isArchived")),
            }
        print("chunk %d-%d ok" % (start, start + len(chunk)), flush=True)
        time.sleep(1.2)
    return out


def main() -> int:
    slugs = (ROOT / "_cloned_gaps.txt").read_text(encoding="utf-8").split()
    tok = token()
    if not tok:
        print("no GITHUB_TOKEN in .env")
        return 2
    out = fetch(slugs, tok)
    OUT.write_text(json.dumps(out, indent=0, ensure_ascii=False), encoding="utf-8")
    got = sum(1 for v in out.values() if v.get("desc"))
    print("fetched:", len(out), "| with description:", got)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
