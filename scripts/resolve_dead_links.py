"""Try to resolve dead GitHub links by searching for the repo name.

For every row with a 404 we ask GitHub's repository search for the repo name and
record the best candidate (same name, different owner/rename).  Results are
candidates for the user to confirm — nothing is integrated automatically.

Run: python scripts/resolve_dead_links.py [--limit N]
Writes brain/data/dead_link_resolution.json
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "brain" / "data" / "dead_link_resolution.json"
UA = {"User-Agent": "oktimas-dead-link-resolver",
      "Accept": "application/vnd.github+json"}


def search(name: str) -> list:
    url = ("https://api.github.com/search/repositories?q=%s+in:name&per_page=5"
           % urllib.parse.quote(name))
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data.get("items", [])
    except Exception:
        return []


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--programme", default="B2", choices=["B2", "B3"])
    args = ap.parse_args()
    if args.programme == "B2":
        audit = json.loads((ROOT / "docs" / "VERIFY_ALL_REPOS.json").read_text(encoding="utf-8"))
        dead = audit.get("dead_rows", [])[: args.limit or None]
    else:
        rows = json.loads((ROOT / "brain" / "data" / "programme_b3_specs.json")
                          .read_text(encoding="utf-8"))
        dead = [{"slug": r["slug"]} for r in rows
                if not r.get("duplicate_of")
                and str(r.get("link_status")) in ("missing", "org_missing", "canonical_dead")]
        dead = dead[: args.limit or None]
    results = {}
    for i, row in enumerate(dead, 1):
        slug = row["slug"]
        name = slug.split("/")[-1]
        items = search(name)
        want_owner = slug.split("/")[0].lower()
        exact = [it for it in items
                 if str(it.get("name", "")).lower() == name.lower()
                 and not it.get("fork")]
        exact.sort(key=lambda it: (-(str(it.get("owner", {}).get("login", "")).lower()
                                     == want_owner), -(it.get("stargazers_count") or 0)))
        candidates = [{"full_name": it.get("full_name"), "stars": it.get("stargazers_count"),
                       "fork": bool(it.get("fork")),
                       "desc": (it.get("description") or "")[:120],
                       "license": (it.get("license") or {}).get("spdx_id")}
                      for it in exact[:3]]
        results[slug] = {"name": name, "candidates": candidates,
                         "resolved": bool(exact)}
        print("%-45s -> %s" % (slug, candidates[0]["full_name"] if candidates else "none"),
              flush=True)
        time.sleep(6.5)
    out_path = (ROOT / "brain" / "data" /
                ("dead_link_resolution.json" if args.programme == "B2"
                 else "dead_link_resolution_b3.json"))
    out_path.write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
    print("resolved:", sum(1 for v in results.values() if v["resolved"]), "/", len(results))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
