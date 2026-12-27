#!/usr/bin/env python3
"""Verify every slug in Hassan's eleventh list (#1-#650) against GitHub.

Why this exists: most rows carry the user's "check karo" flag and many slugs
were hand-written guesses.  The list must never be renumbered or silently
repaired, so this script records the truth per row in
`brain/data/empire_batch_650v11_url_check.json`:

    num        -> row number from the list (immutable)
    slug       -> the slug exactly as the user wrote it
    status     -> ok | not-found | error
    full_name  -> canonical owner/repo as GitHub reports it
    license    -> SPDX id from the API (metadata level, not the file)
    size_kb    -> repo size on GitHub
    archived   -> upstream archived flag

Run: python scripts/verify_lesson_650v11_urls.py [--limit N] [--workers 8]
"""
from __future__ import annotations

import argparse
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

LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_650v11.txt"
OUT_FILE = ROOT / "brain" / "data" / "empire_batch_650v11_url_check.json"
API = "https://api.github.com/repos/"


def _token() -> str:
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return os.environ.get("GITHUB_TOKEN", "").strip()


TOKEN = _token()
_LOCK = threading.Lock()
_REMAINING = {"n": None}


def _call(slug: str) -> dict:
    req = urllib.request.Request(
        API + slug,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "oktimas-repo-sync",
            **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}),
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.load(resp)
            with _LOCK:
                left = resp.headers.get("X-RateLimit-Remaining")
                if left is not None:
                    _REMAINING["n"] = int(left)
            lic = (data.get("license") or {}).get("spdx_id") or "NOASSERTION"
            return {
                "status": "ok",
                "full_name": data.get("full_name") or slug,
                "license": lic,
                "size_kb": int(data.get("size") or 0),
                "archived": bool(data.get("archived")),
                "default_branch": data.get("default_branch") or "main",
                "stars": int(data.get("stargazers_count") or 0),
                "language": data.get("language") or "",
                "description": (data.get("description") or "")[:300],
                "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            }
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return {"status": "not-found", "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        if exc.code in (403, 429):
            time.sleep(30)
            return _call(slug)
        return {"status": "error", "http": exc.code,
                "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    except Exception as exc:  # noqa: BLE001
        return {"status": "error", "error": str(exc)[:200],
                "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}


def rows() -> list:
    out = []
    for line in LIST_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("|")
        num = int(parts[0])
        slug = parts[1].strip()
        flag = parts[2].strip() if len(parts) > 2 else ""
        out.append({"num": num, "slug": slug, "flag": flag})
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()

    data = json.loads(OUT_FILE.read_text(encoding="utf-8")) if OUT_FILE.exists() else {}
    todo = rows()
    if args.limit:
        todo = todo[: args.limit]
    todo = [r for r in todo if not (data.get(str(r["num"]), {}).get("status") == "ok")]
    print("checking %d slugs (workers=%d, token=%s)" % (len(todo), args.workers, "yes" if TOKEN else "NO"))

    done = {"n": 0}

    def work(row):
        res = _call(row["slug"])
        res["slug"] = row["slug"]
        res["flag"] = row["flag"]
        with _LOCK:
            data[str(row["num"])] = res
            done["n"] += 1
            if done["n"] % 25 == 0:
                print("  %d/%d (rate left %s)" % (done["n"], len(todo), _REMAINING["n"]), flush=True)
                _save(data)

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(work, todo))

    _save(data)
    ok = sum(1 for v in data.values() if v.get("status") == "ok")
    nf = sum(1 for v in data.values() if v.get("status") == "not-found")
    er = sum(1 for v in data.values() if v.get("status") == "error")
    print("TOTAL %d Â· ok %d Â· not-found %d Â· error %d" % (len(data), ok, nf, er))
    return 0


def _save(data: dict) -> None:
    tmp = OUT_FILE.with_suffix(".tmp")
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "list_file": "brain/data/empire_user_list_650v11.txt",
        "rate_limit_remaining": _REMAINING["n"],
        "rows": data,
    }
    tmp.write_text(json.dumps(payload, indent=1, ensure_ascii=False, sort_keys=True), encoding="utf-8")
    tmp.replace(OUT_FILE)


if __name__ == "__main__":
    sys.exit(main())

