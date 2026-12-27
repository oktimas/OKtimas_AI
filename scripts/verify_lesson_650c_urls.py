#!/usr/bin/env python3
"""Verify every slug in Hassan's eighth list (#1-#650) against GitHub.

Why this exists: 526 of the 650 rows carry the user's "check karo" flag.  The
list must never be renumbered or silently repaired, so this script records the
truth per row in `brain/data/empire_batch_650c_url_check.json`:

    num        -> row number from the list (immutable)
    slug       -> the slug exactly as the user wrote it
    status     -> ok | not-found | error
    full_name  -> canonical owner/repo as GitHub reports it (aliases resolved)
    license    -> SPDX id from the API (metadata level, not the file)
    size_kb    -> repo size on GitHub
    archived   -> upstream archived flag

The parser (`brain/user_batch_650c.py`) reads this file: a `not-found` row is
excluded from the programme with an honest reason instead of being invented.

Run: python scripts/verify_lesson_650c_urls.py [--limit N] [--workers 6]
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

LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_650c.txt"
OUT_FILE = ROOT / "brain" / "data" / "empire_batch_650c_url_check.json"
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
                "html_url": data.get("html_url") or f"https://github.com/{slug}",
                "description": (data.get("description") or "")[:200],
            }
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return {"status": "not-found", "http": 404}
        if exc.code in (403, 429):
            return {"status": "rate-limited", "http": exc.code}
        return {"status": "error", "http": exc.code, "detail": str(exc)[:120]}
    except Exception as exc:  # noqa: BLE001 - network hiccups are recorded, not raised
        return {"status": "error", "detail": str(exc)[:120]}


def load_rows() -> list[tuple[int, str, str]]:
    rows = []
    for raw in LIST_FILE.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        while len(parts) < 3:
            parts.append("")
        try:
            rows.append((int(parts[0]), parts[1], parts[2]))
        except ValueError:
            continue
    return rows


def main() -> int:
    global LIST_FILE, OUT_FILE
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--list", default="", help="list fixture (default: the 650c list)")
    ap.add_argument("--out", default="", help="output json (default: the 650c url_check file)")
    args = ap.parse_args()

    if args.list:
        LIST_FILE = Path(args.list)
        if not LIST_FILE.is_absolute():
            LIST_FILE = ROOT / LIST_FILE
    if args.out:
        OUT_FILE = Path(args.out)
        if not OUT_FILE.is_absolute():
            OUT_FILE = ROOT / OUT_FILE

    rows = load_rows()
    todo = [(n, s) for n, s, _ in rows if s not in ("", "-")]
    if args.limit:
        todo = todo[: args.limit]

    existing: dict = {}
    if OUT_FILE.exists():
        try:
            existing = json.loads(OUT_FILE.read_text(encoding="utf-8")).get("rows", {})
        except Exception:
            existing = {}
    # re-check only rows that are absent or previously errored
    pending = [(n, s) for n, s in todo
               if str(n) not in existing
               or existing[str(n)].get("status") in ("error", "rate-limited")]
    print(f"rows in list: {len(rows)} | to verify: {len(todo)} | pending: {len(pending)}")

    def work(item):
        num, slug = item
        res = _call(slug)
        res["slug"] = slug
        return num, res

    done = 0
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for num, res in pool.map(work, pending):
            existing[str(num)] = res
            done += 1
            if done % 50 == 0:
                print(f"  {done}/{len(pending)} … rate-limit remaining={_REMAINING['n']}")

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "list_file": str(LIST_FILE.relative_to(ROOT)).replace("\\", "/"),
        "rate_limit_remaining": _REMAINING["n"],
        "rows": {k: existing[k] for k in sorted(existing, key=lambda x: int(x))},
    }
    OUT_FILE.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")

    counts: dict[str, int] = {}
    for res in existing.values():
        counts[res.get("status", "?")] = counts.get(res.get("status", "?"), 0) + 1
    renamed = [r for r in existing.values()
               if r.get("status") == "ok" and r.get("full_name", "").lower() != r.get("slug", "").lower()]
    print("status:", counts)
    print("renamed/aliased:", len(renamed))
    for r in renamed[:12]:
        print("   ", r["slug"], "->", r["full_name"])
    print("wrote", OUT_FILE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
