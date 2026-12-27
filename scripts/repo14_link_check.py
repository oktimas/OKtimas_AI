# -*- coding: utf-8 -*-
"""Check every Batch-14 repo URL: live / redirect / dead (404).

Kyun
    `no_license_file` do bilkul alag cheezon me se aata hai: repo maujood hai
    magar licence file nahi, ya repo hi 404 hai. Matrix me ye farq dikhna zaroori
    hai — warna "licence unverified" aur "upstream dead" ek jaisa lagta hai.

Usage:
  python scripts/repo14_link_check.py            # 600 HEAD requests
Output: docs/repo14_links_2026-12-10.json  {num, repo, status, final_url}
"""
import json
import os
import sys
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from batch14_license_check import rows  # noqa: E402

OUT = os.path.join(ROOT, "docs", "repo14_links_2026-12-10.json")


def head(url):
    req = urllib.request.Request(url, method="HEAD",
                                 headers={"User-Agent": "OKTIMAS/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return {"status": resp.status, "final_url": resp.geturl()}
    except urllib.error.HTTPError as exc:
        return {"status": exc.code, "final_url": url}
    except Exception as exc:  # noqa: BLE001
        return {"status": 0, "error": str(exc)[:120], "final_url": url}


def main():
    out = []
    for num, path in rows():
        url = "https://github.com/" + path
        info = head(url)
        rec = {"num": num, "repo": path, "status": info["status"],
               "final_url": info.get("final_url", url)}
        if info.get("error"):
            rec["error"] = info["error"]
        out.append(rec)
        state = "LIVE" if info["status"] == 200 else (
            "DEAD" if info["status"] == 404 else str(info["status"]))
        print("%3d %-52s %s" % (num, path, state), flush=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    dead = [r for r in out if r["status"] == 404]
    print("checked=%d dead=%d -> %s" % (len(out), len(dead), OUT))


if __name__ == "__main__":
    main()
