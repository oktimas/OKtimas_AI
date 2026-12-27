# -*- coding: utf-8 -*-
"""Galaxy metadata fetcher — har repo ka REAL data (license, desc, stars, lang).

Source of truth: GitHub REST API (aur GitLab API non-github repos ke liye).
Token `.env` ke GITHUB_TOKEN se aata hai — token kabhi log/print nahi hota.

Output: data/galaxy/meta.json  (resumable — jo fetch ho gaya wo dobara nahi)
Usage:
    python -m scripts.galaxy.fetch_meta            # missing entries fetch karo
    python -m scripts.galaxy.fetch_meta --all      # stale entries refresh (7+ din)
    python -m scripts.galaxy.fetch_meta --limit 50 # sirf 50
"""
from __future__ import annotations

import json
import os
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

META_PATH = os.path.join(BASE, "data", "galaxy", "meta.json")
MANIFEST_PATH = os.path.join(BASE, "data", "galaxy", "manifest.json")
UA = "OKTIMAS-Galaxy/1.0 (+local integration mission)"

_lock = threading.Lock()
_rate = {"remaining": 5000, "reset": 0}


def _token() -> str:
    tok = os.environ.get("GITHUB_TOKEN", "").strip().strip('"')
    if tok:
        return tok
    env_path = os.path.join(BASE, ".env")
    if os.path.isfile(env_path):
        with open(env_path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if line.strip().startswith("GITHUB_TOKEN"):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


TOKEN = _token()


def _get(url: str, accept: str = "application/vnd.github+json") -> tuple[int, dict | None]:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
    if TOKEN and "github" in url:
        req.add_header("Authorization", f"Bearer {TOKEN}")
        req.add_header("X-GitHub-Api-Version", "2022-11-28")
    try:
        with urllib.request.urlopen(req, timeout=40) as resp:
            with _lock:
                rem = resp.headers.get("X-RateLimit-Remaining")
                if rem and rem.isdigit():
                    _rate["remaining"] = int(rem)
                reset = resp.headers.get("X-RateLimit-Reset")
                if reset and reset.isdigit():
                    _rate["reset"] = int(reset)
            body = resp.read().decode("utf-8", "replace")
            return resp.status, json.loads(body)
    except urllib.error.HTTPError as exc:
        return exc.code, None
    except Exception:  # noqa: BLE001 — network hiccup = retry next run
        return 0, None


def _wait_if_needed() -> None:
    with _lock:
        remaining, reset = _rate["remaining"], _rate["reset"]
    if remaining < 30 and reset:
        wait = max(0, reset - int(time.time())) + 5
        if wait > 0:
            print(f"  rate-limit: {remaining} left — {wait}s wait", flush=True)
            time.sleep(min(wait, 900))


def fetch_github(owner: str, repo: str) -> dict | None:
    status, data = _get(f"https://api.github.com/repos/{owner}/{repo}")
    if status == 200 and isinstance(data, dict):
        lic = data.get("license") or {}
        return {
            "source": "github-api",
            "full_name": data.get("full_name"),
            "name": data.get("name"),
            "owner": (data.get("owner") or {}).get("login"),
            "description": (data.get("description") or "")[:600],
            "license_spdx": lic.get("spdx_id") or data.get("license_key") or "",
            "license_name": lic.get("name") or "",
            "language": data.get("language") or "",
            "stars": data.get("stargazers_count") or 0,
            "forks": data.get("forks_count") or 0,
            "archived": bool(data.get("archived")),
            "fork": bool(data.get("fork")),
            "default_branch": data.get("default_branch") or "main",
            "size_kb": data.get("size") or 0,
            "pushed_at": data.get("pushed_at") or "",
            "created_at": data.get("created_at") or "",
            "html_url": data.get("html_url") or "",
            "topics": (data.get("topics") or [])[:12],
            "homepage": data.get("homepage") or "",
            "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "http_status": status,
        }
    return {"source": "github-api", "http_status": status,
            "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%S")}


def fetch_gitlab(path: str) -> dict | None:
    enc = urllib.parse.quote(path, safe="")
    status, data = _get(f"https://gitlab.com/api/v4/projects/{enc}", accept="application/json")
    if status == 200 and isinstance(data, dict):
        return {
            "source": "gitlab-api",
            "full_name": data.get("path_with_namespace"),
            "name": data.get("name"),
            "owner": (data.get("namespace") or {}).get("full_path", ""),
            "description": (data.get("description") or "")[:600],
            "license_spdx": data.get("license", {}).get("key", "") if isinstance(data.get("license"), dict) else "",
            "license_name": data.get("license", {}).get("name", "") if isinstance(data.get("license"), dict) else "",
            "language": "",
            "stars": data.get("star_count") or 0,
            "forks": data.get("forks_count") or 0,
            "archived": bool(data.get("archived")),
            "default_branch": data.get("default_branch") or "main",
            "size_kb": int((data.get("statistics") or {}).get("repository_size", 0) / 1024) or 0,
            "pushed_at": data.get("last_activity_at") or "",
            "html_url": data.get("web_url") or "",
            "topics": data.get("topics") or [],
            "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "http_status": status,
        }
    return {"source": "gitlab-api", "http_status": status,
            "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%S")}


def _load(path: str) -> dict:
    if os.path.isfile(path):
        try:
            with open(path, encoding="utf-8") as fh:
                return json.load(fh)
        except Exception:  # noqa: BLE001
            return {}
    return {}


def _save(path: str, obj) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def _needs(entry: dict, meta: dict, refresh_days: int, refetch_broken: bool = False) -> bool:
    cur = meta.get(str(entry["id"]))
    if not cur:
        return True
    if cur.get("http_status") in (404, 451):
        # URL fix ke baad dobara try karna ho to --refetch-broken
        return refetch_broken
    if not cur.get("full_name"):
        # non-api host: sirf tab retry jab host API-supported ho
        return False
    ts = cur.get("fetched_at", "")
    if refresh_days <= 0:
        return False
    try:
        age = time.time() - time.mktime(time.strptime(ts, "%Y-%m-%dT%H:%M:%S"))
    except Exception:  # noqa: BLE001
        return True
    return age > refresh_days * 86400


def main(argv: list[str]) -> int:
    from scripts.galaxy import manifest as mf

    if not os.path.isfile(MANIFEST_PATH):
        os.makedirs(os.path.dirname(MANIFEST_PATH), exist_ok=True)
        with open(MANIFEST_PATH, "w", encoding="utf-8") as fh:
            json.dump({"entries": mf.load_entries()}, fh, ensure_ascii=False, indent=1)

    rows = mf.load_entries()
    meta = _load(META_PATH)
    refresh_days = 7 if "--all" in argv else 0
    limit = 0
    if "--limit" in argv:
        limit = int(argv[argv.index("--limit") + 1])

    todo = [r for r in rows if r["kind"] == "repo"
            and _needs(r, meta, refresh_days, "--refetch-broken" in argv
                       or "--refetch-all" in argv)]
    if limit:
        todo = todo[:limit]
    print(f"entries: {len(rows)} | repo: {sum(1 for r in rows if r['kind'] == 'repo')} "
          f"| to fetch: {len(todo)} | token: {'yes' if TOKEN else 'NO'}", flush=True)

    done = [0]

    def work(entry: dict) -> tuple[int, dict]:
        _wait_if_needed()
        url = entry["url"]
        if "github.com" in url:
            res = fetch_github(entry["owner"], entry["repo"])
        elif "gitlab.com" in url:
            res = fetch_gitlab(f"{entry['owner']}/{entry['repo']}")
        else:
            res = {"source": "non-api", "http_status": 0,
                   "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%S")}
        with _lock:
            done[0] += 1
            if done[0] % 25 == 0:
                _save(META_PATH, meta)
                print(f"  fetched {done[0]}/{len(todo)} (rate left {_rate['remaining']})", flush=True)
        return entry["id"], res

    with ThreadPoolExecutor(max_workers=6) as pool:
        for rid, res in pool.map(work, todo):
            with _lock:
                meta[str(rid)] = res
    _save(META_PATH, meta)

    ok = sum(1 for v in meta.values() if v.get("full_name"))
    n404 = sum(1 for v in meta.values() if v.get("http_status") in (404, 451))
    print(f"saved {META_PATH}\n  resolved: {ok} | 404/unavailable: {n404} | total cached: {len(meta)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
