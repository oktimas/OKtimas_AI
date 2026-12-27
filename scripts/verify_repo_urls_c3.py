"""Verify every repo URL in a repo catalog actually exists.

GitHub API ka unauthenticated limit (60/hr) bachane ke liye plain HTTPS use hota
hai: 200 = exists, 301/302 = rename (final URL canonical), 404 = missing.

Usage:
    python -B scripts/verify_repo_urls_c3.py                  # catalog C3 -> docs/repo_url_check_c3.json
    python -B scripts/verify_repo_urls_c3.py --wave c4        # catalog C4 -> docs/repo_url_check_c4.json
"""

from __future__ import annotations

import argparse
import importlib
import json
import os
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

WAVES = {
    "c3": ("repo_catalog_c3", "repo_url_check_c3.json"),
    "c4": ("repo_catalog_c4", "repo_url_check_c4.json"),
    "g": ("repo_catalog_g", "repo_url_check_g.json"),
}

UA = {"User-Agent": "Mozilla/5.0 (compatible; OKTIMAS-repo-check/1.0)"}


def check(repo: str):
    url = "https://github.com/" + repo
    req = urllib.request.Request(url, headers=UA, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=25) as fh:
            final = fh.geturl()
            status = fh.status
    except urllib.error.HTTPError as exc:
        final = exc.geturl() if hasattr(exc, "geturl") else url
        status = exc.code
    except Exception as exc:  # network hiccup: honest unknown
        return {"status": 0, "final": "", "error": "%s: %s" % (type(exc).__name__, exc)}
    canonical = final.split("github.com/", 1)[-1].strip("/")
    return {"status": status, "final": canonical}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wave", choices=sorted(WAVES), default="c3")
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    mod_name, default_out = WAVES[args.wave]
    catalog = importlib.import_module(mod_name)
    OUT = args.out or os.path.join(BASE, "docs", default_out)

    cache = {}
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as fh:
            cache = json.load(fh).get("rows", {})

    rows = catalog.CATALOG
    for i, row in enumerate(rows, 1):
        num, _name, _slug, repo = row[0], row[1], row[2], row[3]
        key = str(num)
        if key in cache and cache[key].get("status") in (200, 404):
            continue
        cache[key] = {"repo": repo}
        cache[key].update(check(repo))
        if i % 50 == 0:
            print("checked %d/%d" % (i, len(rows)), flush=True)
            with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
                json.dump({"rows": cache}, fh, indent=1, ensure_ascii=False)
        time.sleep(0.35)

    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"rows": cache}, fh, indent=1, ensure_ascii=False)

    ok = sum(1 for v in cache.values() if v.get("status") == 200)
    moved = [k for k, v in cache.items()
             if v.get("status") in (200, 301, 302) and v.get("final")
             and v.get("final", "").lower() != v.get("repo", "").lower()]
    gone = [k for k, v in cache.items() if v.get("status") == 404]
    print("checked: %d | ok: %d | renamed: %d | missing: %d"
          % (len(cache), ok, len(moved), len(gone)))
    for k in moved[:20]:
        print("  renamed %s: %s -> %s" % (k, cache[k]["repo"], cache[k]["final"]))
    for k in gone[:20]:
        print("  missing %s: %s" % (k, cache[k]["repo"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
