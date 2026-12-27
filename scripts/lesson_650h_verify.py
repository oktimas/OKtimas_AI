#!/usr/bin/env python3
"""Verify every slug of Hassan's ninth list against the GitHub API.

Writes one row per list row into `brain/data/empire_batch_<batch>_url_check.json`:

    num        -> row number from the list (immutable)
    slug       -> the slug exactly as the user wrote it
    status     -> ok | not-found | error | rate-limited
    full_name  -> canonical owner/repo GitHub reports (rename detection)
    license    -> SPDX id from API metadata (NOT licence-file truth)
    size_kb    -> repo size on GitHub
    archived   -> upstream archived flag
    default_branch

A `not-found` row is real evidence: the user's guessed slug does not exist and
must be resolved by label, never silently "fixed".

Run: python scripts/lesson_650h_verify.py --batch 650h [--workers 8] [--limit N]
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
DATA = ROOT / "brain" / "data"
API = "https://api.github.com/repos/"
LOCK = threading.Lock()
SEEN_REMAINING = {"n": None}


def _load_prepare():
    spec = importlib.util.spec_from_file_location(
        "prepare_650", ROOT / "scripts" / "prepare_lesson_650g_list.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _token() -> str:
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return os.environ.get("GITHUB_TOKEN", "").strip()


TOKEN = _token()


def call(slug: str) -> dict:
    req = urllib.request.Request(
        API + slug,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "oktimas-repo-sync",
            "X-GitHub-Api-Version": "2022-11-28",
            **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}),
        },
    )
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.load(resp)
                with LOCK:
                    left = resp.headers.get("X-RateLimit-Remaining")
                    if left is not None:
                        SEEN_REMAINING["n"] = int(left)
                lic = (data.get("license") or {}).get("spdx_id") or "NOASSERTION"
                return {
                    "status": "ok",
                    "full_name": data.get("full_name") or slug,
                    "license": lic,
                    "size_kb": int(data.get("size") or 0),
                    "archived": bool(data.get("archived")),
                    "default_branch": data.get("default_branch") or "main",
                    "html_url": data.get("html_url") or f"https://github.com/{slug}",
                    "description": (data.get("description") or "")[:200],
                    "stars": int(data.get("stargazers_count") or 0),
                }
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return {"status": "not-found", "http": 404}
            if exc.code in (403, 429):
                wait = 20 * (attempt + 1)
                time.sleep(wait)
                continue
            return {"status": "error", "http": exc.code, "detail": str(exc)[:120]}
        except Exception as exc:  # noqa: BLE001 - record, never raise
            time.sleep(2 * (attempt + 1))
            last = str(exc)[:120]
            if attempt == 3:
                return {"status": "error", "detail": last}
    return {"status": "rate-limited", "http": 403}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch", default="650h")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    prep = _load_prepare()
    raw = DATA / "empire_user_list_650g_raw.txt"
    rows, problems = prep.parse(raw)
    if problems:
        print("LIST PROBLEMS:", problems[:5])
    list_file, _ = prep.write(rows, args.batch)
    print(f"list rows: {len(rows)} -> {list_file.name}")

    todo = [(r["num"], r["slug"]) for r in rows if r["slug"] and r["slug"] != "-"]
    if args.limit:
        todo = todo[: args.limit]

    out_file = DATA / f"empire_batch_{args.batch}_url_check.json"
    results: dict[str, dict] = {}
    t0 = time.time()

    def work(item):
        num, slug = item
        res = call(slug)
        res["slug"] = slug
        with LOCK:
            done = len(results) + 1
            if done % 50 == 0:
                print(f"  {done}/{len(todo)} verified  ({time.time()-t0:.0f}s, "
                      f"rate-left={SEEN_REMAINING['n']})", flush=True)
        return num, res

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for num, res in pool.map(work, todo):
            results[str(num)] = res

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "batch": args.batch,
        "list_file": str(list_file.relative_to(ROOT)).replace("\\", "/"),
        "rate_limit_remaining": SEEN_REMAINING["n"],
        "rows": {k: results[k] for k in sorted(results, key=int)},
    }
    out_file.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")

    counts: dict[str, int] = {}
    for r in results.values():
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    renamed = [r for r in results.values()
               if r["status"] == "ok" and r["full_name"].lower() != r["slug"].lower()]
    print(f"status: {counts}")
    print(f"renamed upstream: {len(renamed)}")
    for r in renamed[:15]:
        print("   ", r["slug"], "->", r["full_name"])
    print(f"wrote {out_file.relative_to(ROOT)} in {time.time()-t0:.0f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
