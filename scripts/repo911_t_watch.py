#!/usr/bin/env python
"""Wait for a real large store (1 TB TeraBox T:, or any >=500 GB volume), then
sync repo911 tarballs into it — resumes automatically if the drive flickers.

Measured 2026-12-23: the TeraBox T: (1 TB) mount vanishes for minutes at a time.
Instead of fighting it manually, this watcher:

    1. polls every 30 s for a >=500 GB mounted volume (prefers T:)
    2. when present: creates <drive>:/OKTIMAS_TARBALLS
    3. runs scripts/repo911_tarball_store.py for tier A (334 small repos, ~4.8 GB)
       then tier B (176, ~28.6 GB) — resumable, skips whatever already exists
       in any store
    4. if the volume vanishes mid-run, goes back to waiting and resumes
    5. stops after `--max-rounds` passes or when the backlog is done

Usage: python scripts/repo911_t_watch.py [--once] [--max-rounds 6] [--tier A]
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable
STORE_NAME = "OKTIMAS_TARBALLS"


def find_big_volume() -> Path | None:
    """Best mounted volume with a huge capacity (1 TB TeraBox or similar)."""
    best: tuple[float, str] | None = None
    for letter in "TUVWXYZQRSTPONMLKJIHGFED":
        root = Path(f"{letter}:/")
        try:
            if not root.is_dir():
                continue
            usage = shutil.disk_usage(str(root))
        except OSError:
            continue
        gb = usage.total / (1024 ** 3)
        if gb >= 500 and usage.free > 5 * 1024 ** 3:
            if best is None or usage.free > best[0]:
                best = (usage.free, letter)
    return Path(f"{best[1]}:/") if best else None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true", help="one pass, no waiting")
    ap.add_argument("--max-rounds", type=int, default=12)
    ap.add_argument("--tier", default="A,B", help="tiers to sync, in order")
    ap.add_argument("--poll", type=int, default=30)
    args = ap.parse_args()

    tiers = [t.strip().upper() for t in args.tier.split(",") if t.strip()]
    rounds = 0
    while rounds < args.max_rounds:
        vol = find_big_volume()
        if vol is None:
            if args.once:
                print("no >=500 GB volume mounted — nothing to do")
                return 1
            print(f"[{time.strftime('%H:%M:%S')}] waiting for 1 TB volume...")
            time.sleep(args.poll)
            continue
        rounds += 1
        store = vol / STORE_NAME
        try:
            store.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            print(f"[{time.strftime('%H:%M:%S')}] round {rounds}: store vanished "
                  f"({str(exc)[:60]}) — waiting")
            time.sleep(args.poll)
            rounds -= 1
            continue
        print(f"[{time.strftime('%H:%M:%S')}] round {rounds}: syncing to {store}")
        for tier in tiers:
            cmd = [PY, str(ROOT / "scripts" / "repo911_tarball_store.py"),
                   "--tier", tier, "--store", str(store), "--min-free-gb", "2.0"]
            print(">>>", " ".join(cmd[1:]), flush=True)
            proc = subprocess.run(cmd, cwd=str(ROOT))
            print(f"[{time.strftime('%H:%M:%S')}] tier {tier} exit={proc.returncode}",
                  flush=True)
            if proc.returncode != 0:
                print("  store probably vanished — back to waiting")
                break
        if args.once:
            break
        # if the drive is still there and tier B finished, one more pass is cheap
        time.sleep(args.poll)
    print("watcher done")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
