# -*- coding: utf-8 -*-
"""Verify repo URLs — har manifest link asli HTTP check se saabit karo.

GitHub API quota bachane ke liye plain HTTP GET (no token) use hota hai.
Output: data/galaxy/url_status.json  {id: {url, status, final_url, ok}}

Usage:
    python -m scripts.galaxy.verify_urls              # sirf jo verify nahi hue
    python -m scripts.galaxy.verify_urls --all        # sab dobara
    python -m scripts.galaxy.verify_urls --only 1 2 3
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

DATA = os.path.join(BASE, "data", "galaxy")
OUT = os.path.join(DATA, "url_status.json")
UA = "Mozilla/5.0 (compatible; OKTIMAS-Galaxy/1.0)"


def check(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": UA}, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return {"status": resp.status, "ok": 200 <= resp.status < 400,
                    "final_url": resp.geturl()}
    except urllib.error.HTTPError as exc:
        return {"status": exc.code, "ok": False, "final_url": url}
    except Exception as exc:  # noqa: BLE001
        return {"status": 0, "ok": False, "final_url": url,
                "error": f"{type(exc).__name__}: {exc}"[:120]}


def main(argv: list[str]) -> int:
    from scripts.galaxy import manifest as mf

    rows = [r for r in mf.load_entries() if r["kind"] == "repo"]
    state = {}
    if os.path.isfile(OUT) and "--all" not in argv:
        with open(OUT, encoding="utf-8") as fh:
            state = json.load(fh)
    only = None
    if "--only" in argv:
        only = {int(x) for x in argv[argv.index("--only") + 1:] if x.isdigit()}

    todo = [r for r in rows
            if (only and r["id"] in only)
            or (not only and (str(r["id"]) not in state or not state[str(r["id"])].get("ok")))]
    if only is None and "--all" in argv:
        todo = rows
    print(f"checking {len(todo)} urls (total repo entries {len(rows)})", flush=True)

    done = [0]

    def work(r: dict):
        res = check(r["url"])
        with_delay = dict(r_url=r["url"], **res, ts=time.strftime("%Y-%m-%dT%H:%M:%S"))
        done[0] += 1
        if done[0] % 25 == 0:
            print(f"  {done[0]}/{len(todo)}", flush=True)
        return r["id"], with_delay

    with ThreadPoolExecutor(max_workers=6) as pool:
        for rid, res in pool.map(work, todo):
            state[str(rid)] = res
    os.makedirs(DATA, exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=1, ensure_ascii=False)

    ok = sum(1 for v in state.values() if v.get("ok"))
    bad = sorted((int(k), v["status"], v["r_url"]) for k, v in state.items() if not v.get("ok"))
    print(f"\nreached: {ok}/{len(state)}")
    if bad:
        print(f"broken ({len(bad)}): pehle 25 ->")
        for rid, status, url in bad[:25]:
            print(f"  #{rid:<4} {status:<4} {url}")
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
