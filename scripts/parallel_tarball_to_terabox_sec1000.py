#!/usr/bin/env python3
"""Parallel version of the sec1000 -> 1 TB TeraBox (T:) tarball uploader.

The single-threaded uploader measured ~6 repos / 100 s because TeraBox's rclone
mount (`--vfs-cache-mode off`, ~4 MB/s cap) is latency-bound on every file write.
This runs several uploads concurrently (download to a local temp file, then one
size-verified write to T:), sharing one ledger with a lock.

Run:
    python scripts/parallel_tarball_to_terabox_sec1000.py --max-seconds 180 --threads 5
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import tarball_to_terabox_sec1000 as t  # noqa: E402

STATE = {"done": 0, "failed": 0, "stop": False, "mount_down": 0}
LOCK = threading.Lock()
LEDGER: dict = {}
NEXT = {"i": 0}


def take_row(rows):
    with LOCK:
        while NEXT["i"] < len(rows):
            row = rows[NEXT["i"]]
            NEXT["i"] += 1
            num = str(row["num"])
            prior = LEDGER.get(num, {})
            if prior.get("state") == "uploaded":
                continue
            return row
        return None


def worker(row, deadline_global: float, per_repo: int) -> None:
    num = str(row["num"])
    if time.time() > deadline_global or STATE["stop"]:
        return
    if not t.wait_for_t(25):
        with LOCK:
            STATE["mount_down"] += 1
            if STATE["mount_down"] >= 3:
                STATE["stop"] = True
        return
    try:
        os.makedirs(t.ROOT_T, exist_ok=True)
    except Exception:
        pass
    deadline = min(deadline_global, time.time() + per_repo)
    t0 = time.time()
    remote = Path(t.ROOT_T) / ("%s__%s.tar.gz" % tuple(row["slug"].split("/", 1)))
    ok, werr, nbytes = t.stream_upload(row["slug"], remote, deadline, attempts=2)
    elapsed = round(time.time() - t0, 1)
    with LOCK:
        if ok:
            LEDGER[num] = {"slug": row["slug"], "state": "uploaded", "path": str(remote),
                           "bytes": nbytes, "size_mb": round(nbytes / (1024 ** 2), 2),
                           "seconds": elapsed, "at": t.now(), "threads": True}
            STATE["done"] += 1
            print("  %-45s uploaded %7.2f MB %6.1fs" % (
                row["slug"], nbytes / (1024 ** 2), elapsed), flush=True)
        else:
            LEDGER[num] = {"slug": row["slug"], "state": "failed", "path": str(remote),
                           "bytes": nbytes, "why": werr, "seconds": elapsed, "at": t.now()}
            STATE["failed"] += 1
            print("  %-45s FAILED    %7.2f MB %6.1fs %s" % (
                row["slug"], nbytes / (1024 ** 2), elapsed, werr[:60]), flush=True)
        t.save_ledger(LEDGER)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-seconds", type=int, default=180)
    ap.add_argument("--threads", type=int, default=5)
    ap.add_argument("--per-repo-timeout", type=int, default=40)
    ap.add_argument("--max-size-mb", type=float, default=0,
                    help="skip queue rows whose GitHub size is above this (0 = no cap)")
    args = ap.parse_args()

    global LEDGER
    LEDGER = t.load_ledger()
    rows = t.queue()
    if args.max_size_mb > 0:
        before = len(rows)
        rows = [r for r in rows if ((r.get("size_kb") or 0) / 1024.0) <= args.max_size_mb]
        print("size cap %.0f MB: %d -> %d queue rows" % (
            args.max_size_mb, before, len(rows)), flush=True)
    deadline = time.time() + args.max_seconds
    print("T root: %s · queue %d · threads %d · uploaded already %d" % (
        t.ROOT_T, len(rows), args.threads,
        sum(1 for v in LEDGER.values() if v.get("state") == "uploaded")), flush=True)

    started = time.time()
    while time.time() < deadline and not STATE["stop"]:
        batch = []
        for _ in range(args.threads * 2):
            row = take_row(rows)
            if row is None:
                break
            batch.append(row)
        if not batch:
            break
        with ThreadPoolExecutor(max_workers=args.threads) as pool:
            list(pool.map(lambda r: worker(r, deadline, args.per_repo_timeout), batch))

    counts: dict[str, int] = {}
    for r in LEDGER.values():
        counts[r.get("state")] = counts.get(r.get("state"), 0) + 1
    print("burst done in %.0fs · uploaded %d · failed %d · ledger %s" % (
        time.time() - started, STATE["done"], STATE["failed"], counts))
    return 0


if __name__ == "__main__":
    sys.exit(main())
