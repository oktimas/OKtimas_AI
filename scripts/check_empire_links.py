"""Link-truth check: does every one of the 551 repos actually resolve on GitHub?

Writes brain/data/empire_link_check.json with per-repo status (ok / 404 / moved /
error) so the manifest never claims a repo that does not exist.

Run: python scripts/check_empire_links.py [--limit 50]
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "brain" / "data" / "empire_link_check.json"
sys.path.insert(0, str(ROOT))


def check(url: str, timeout: int = 15) -> tuple[int, str]:
    req = urllib.request.Request(url, method="HEAD",
                                 headers={"User-Agent": "oktimas-link-check"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.geturl()
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return 404, url
        # some repos answer 403 to HEAD; retry with GET
        try:
            req2 = urllib.request.Request(url, headers={"User-Agent": "oktimas-link-check"})
            with urllib.request.urlopen(req2, timeout=timeout) as resp:
                return resp.status, resp.geturl()
        except Exception:
            return exc.code, url
    except Exception as exc:  # network / dns
        return -1, str(exc)[:120]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()
    from brain import empire_repos as er
    rows = er.specs()
    if args.limit:
        rows = rows[: args.limit]
    results = {}
    for i, spec in enumerate(rows, 1):
        url = "https://github.com/" + spec["slug"]
        status, final = check(url)
        results[spec["slug"]] = {"status": status, "final": final}
        if i % 50 == 0:
            OUT.write_text(json.dumps(results, indent=1), encoding="utf-8")
            print("%d/%d checked" % (i, len(rows)), flush=True)
    OUT.write_text(json.dumps(results, indent=1), encoding="utf-8")
    bad = {k: v for k, v in results.items() if v["status"] not in (200, 301, 302)}
    print("checked=%d ok=%d bad=%d" % (len(results), len(results) - len(bad), len(bad)))
    for slug, v in list(bad.items())[:30]:
        print("  %-50s %s %s" % (slug, v["status"], str(v.get("final"))[:60]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
