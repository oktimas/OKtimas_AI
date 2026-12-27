#!/usr/bin/env python3
"""Find GitHub rename/re-home candidates for manifest rows still marked `missing`.

Uses GitHub's Search API (`/search/repositories`, 10 req/min unauthenticated,
quota-aware pacing) to look up the same repo name under another owner, then
HEAD-checks every candidate.  Candidates are HINTS for Hassan's decision only —
the manifest is never modified here.

Input : brain/data/empire_specs.json  (link_status == missing, mirrorless skipped)
Output: brain/data/missing_link_candidates_<YYYYMMDD>.json
        repo_sync/state/missing_link_search_cache.json  (resumable search cache)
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
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"


def _mirrorless() -> set:
    out: set = set()
    for modname in ("brain.user_batch_650", "brain.user_batch_948"):
        try:
            mod = __import__(modname, fromlist=["repo_rows"])
            for row in mod.repo_rows():
                if row.get("flag") == "m":
                    out.add(str(row.get("slug_lower", "")).lower())
        except Exception:
            continue
    return out


def _clean(hl: str) -> str:
    text = html_mod.unescape(hl or "")
    text = re.sub(r"<[^>]+>", "", text)
    return text.replace("/", "/")


_API = "https://api.github.com/search/repositories"
_rate = {"remaining": 10.0, "reset": 0.0}


def _pace() -> None:
    """Wait for the per-minute Search API quota when it is exhausted."""
    now = time.time()
    if _rate["remaining"] <= 0 and _rate["reset"] > now:
        wait = min(_rate["reset"] - now + 2, 75)
        print(f"search quota hit — sleeping {wait:.0f}s", flush=True)
        time.sleep(wait)


def _parse_item(item: dict) -> dict:
    owner = (item.get("owner") or {}).get("login") or ""
    rname = item.get("name") or ""
    return {
        "full_name": item.get("full_name") or f"{owner}/{rname}",
        "name": rname,
        "owner": owner,
        "stars": item.get("stargazers_count"),
        "language": item.get("language"),
        "archived": bool(item.get("archived")),
        "mirror": False,
        "fork": bool(item.get("fork")),
        "description": (item.get("description") or "").replace("\n", " ")[:200],
    }


def search(name: str, timeout: int = 20) -> list[dict]:
    q = urllib.parse.quote(f"{name} in:name")
    url = f"{_API}?q={q}&per_page=10"
    for attempt in range(5):
        _pace()
        req = urllib.request.Request(url, headers={
            "User-Agent": UA, "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                _rate["remaining"] = float(resp.headers.get("x-ratelimit-remaining") or 0)
                _rate["reset"] = float(resp.headers.get("x-ratelimit-reset") or 0)
                data = json.loads(resp.read().decode("utf-8"))
            return [_parse_item(it) for it in (data.get("items") or [])]
        except urllib.error.HTTPError as exc:
            try:
                _rate["remaining"] = float(exc.headers.get("x-ratelimit-remaining") or 0)
                _rate["reset"] = float(exc.headers.get("x-ratelimit-reset") or 0)
            except Exception:  # noqa: BLE001
                pass
            if exc.code in (403, 429):
                print(f"  ! {name}: HTTP {exc.code}, quota reset in "
                      f"{max(0, _rate['reset'] - time.time()):.0f}s", flush=True)
                if _rate["reset"] > time.time():
                    _pace()
                else:
                    time.sleep(10)
                continue
            time.sleep(2 + attempt * 2)
        except Exception:  # noqa: BLE001
            time.sleep(3 + attempt * 2)
    return []


def head_ok(full_name: str, timeout: int = 15) -> bool:
    url = f"https://github.com/{full_name}"
    for method in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(url, method=method, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.status == 200
        except Exception:  # noqa: BLE001
            continue
    return False


CACHE_FILE = ROOT / "repo_sync" / "state" / "missing_link_search_cache.json"


def _load_cache() -> dict:
    try:
        return json.loads(CACHE_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _save_cache(cache: dict) -> None:
    tmp = CACHE_FILE.with_suffix(".json.tmp")
    CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, CACHE_FILE)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-seconds", type=float, default=0.0)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    manifest = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    mirrorless = _mirrorless()
    targets = [r for r in manifest
               if str(r.get("link_status")) == "missing"
               and str(r.get("slug", "")).lower() not in mirrorless]
    if args.limit:
        targets = targets[: args.limit]
    print(f"targets: {len(targets)}", flush=True)

    cache = _load_cache()
    names: dict[str, str] = {}
    for row in targets:
        slug = str(row.get("slug", ""))
        name = slug.split("/")[-1]
        names.setdefault(name.lower(), name)
    pending = [nm for key, nm in names.items() if key not in cache]
    print(f"cache hits: {len(names) - len(pending)} · pending searches: {len(pending)}",
          flush=True)

    started = time.time()
    done_now = 0
    for i, nm in enumerate(pending, 1):
        if args.max_seconds and time.time() - started > args.max_seconds:
            print(f"time budget reached: {done_now}/{len(pending)} searched this run",
                  flush=True)
            break
        res = search(nm)
        cache[nm.lower()] = res
        _save_cache(cache)
        done_now += 1
        print(f"search [{i}/{len(pending)}] {nm} -> {len(res)} raw", flush=True)
    _save_cache(cache)
    covered = sum(1 for key in names if key in cache)
    print(f"cache coverage: {covered}/{len(names)}", flush=True)

    by_name: dict[str, dict] = {}
    for row in targets:
        slug = str(row.get("slug", ""))
        name = slug.split("/")[-1]
        results = cache.get(name.lower(), [])
        exact = [c for c in results if c["name"].lower() == name.lower()]
        exact.sort(key=lambda c: -(c.get("stars") or 0))
        by_name[slug] = {"slug": slug, "num": row.get("num"),
                         "list_id": row.get("list_id"),
                         "name": name, "candidates": exact[:5],
                         "all_results": len(results)}

    # HEAD-check every candidate (max 5 per slug), small pool
    pairs = [(slug, c["full_name"]) for slug, info in by_name.items()
             for c in info["candidates"][:5]]
    print(f"HEAD-checking {len(pairs)} candidates...", flush=True)
    ok_map: dict[str, bool] = {}
    with ThreadPoolExecutor(max_workers=6) as pool:
        for (slug, full), ok in zip(pairs, pool.map(lambda p: head_ok(p[1]), pairs)):
            ok_map[full] = ok
    for info in by_name.values():
        for c in info["candidates"]:
            c["head_ok"] = bool(ok_map.get(c["full_name"]))
        info["candidates"] = [c for c in info["candidates"] if c["head_ok"]]

    with_c = sum(1 for v in by_name.values() if v["candidates"])
    stamp = datetime.now().strftime("%Y%m%d")
    out = Path(args.out) if args.out else ROOT / "brain" / "data" / f"missing_link_candidates_{stamp}.json"
    payload = {
        "generated": datetime.now().isoformat(timespec="seconds"),
        "targets": len(targets),
        "slugs_with_candidates": with_c,
        "note": "CANDIDATES ONLY — nothing applied to the manifest; Hassan decides.",
        "rows": list(by_name.values()),
    }
    out.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"with candidates: {with_c}/{len(targets)} -> {out.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
