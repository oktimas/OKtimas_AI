#!/usr/bin/env python3
"""Pin the exact upstream HEAD commit for every repo in Hassan's eighth list.

This machine cannot hold 447 clones right now (C: <0.5 GB free, D: full, F:
writes stall).  A clone's real value for the ledger is *which commit* of *which
remote* we integrated against, and `git ls-remote` gives exactly that without
writing a single byte to disk.

Result -> `brain/data/empire_batch_650c_heads.json`

    python scripts/pin_lesson_650c_heads.py --workers 8
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650c as ub  # noqa: E402

OUT = ROOT / "brain" / "data" / "empire_batch_650c_heads.json"


def head_of(slug: str, branch: str) -> dict:
    url = f"https://github.com/{slug}.git"
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_ASKPASS="echo")
    try:
        proc = subprocess.run(
            ["git", "-c", "credential.helper=", "ls-remote", "--heads", "--tags", url],
            capture_output=True, text=True, timeout=120, env=env)
    except subprocess.TimeoutExpired:
        return {"status": "timeout"}
    except Exception as exc:  # noqa: BLE001
        return {"status": "error", "detail": str(exc)[:120]}
    if proc.returncode != 0:
        return {"status": "failed", "detail": (proc.stderr or "")[-200:]}

    refs: dict = {}
    for line in proc.stdout.splitlines():
        parts = line.split("\t")
        if len(parts) == 2:
            refs[parts[1]] = parts[0]
    head = refs.get(f"refs/heads/{branch}") or next(
        (v for k, v in refs.items() if k.startswith("refs/heads/")), "")
    return {"status": "ok", "head": head, "branch": branch,
            "heads": len([k for k in refs if k.startswith("refs/heads/")]),
            "tags": len([k for k in refs if k.startswith("refs/tags/")])}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    rows: dict = {}
    for r in ub.repo_rows():
        rows.setdefault(r["slug"], r)
    todo = sorted(rows.values(), key=lambda r: r["slug"])
    if args.limit:
        todo = todo[: args.limit]

    existing: dict = {}
    if OUT.exists():
        try:
            existing = json.loads(OUT.read_text(encoding="utf-8")).get("repos", {})
        except Exception:
            existing = {}
    pending = [r for r in todo if r["slug"] not in existing
               or existing[r["slug"]].get("status") != "ok"]
    print(f"repos: {len(todo)} | pending: {len(pending)}")

    done = 0
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(head_of, r["slug"], r.get("default_branch") or "main"): r
                   for r in pending}
        for fut in futures:
            r = futures[fut]
            res = fut.result()
            res["url"] = f"https://github.com/{r['slug']}"
            res["license"] = r.get("license", "")
            existing[r["slug"]] = res
            done += 1
            if done % 25 == 0:
                ok = sum(1 for v in existing.values() if v.get("status") == "ok")
                print(f"  {done}/{len(pending)} pinned ok={ok}")

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "note": "HEAD commit pinned via git ls-remote; no working tree written",
        "repos": {k: existing[k] for k in sorted(existing)},
    }
    OUT.write_text(json.dumps(payload, indent=1), encoding="utf-8")
    ok = sum(1 for v in existing.values() if v.get("status") == "ok")
    print(f"pinned {ok}/{len(existing)} -> {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
