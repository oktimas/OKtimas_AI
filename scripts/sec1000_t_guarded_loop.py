#!/usr/bin/env python3
"""Guarded T: upload loop for the large-repo tail of the sec1000 list.

rclone's TeraBox backend spools every upload under %TEMP% (rclone-spool*).
Failed attempts leak those files; on 2026-12-25 the failed rows left ~5 GB
of spools and filled C:. This loop:

  - deletes orphaned rclone-spool* temp files (locked ones are skipped)
  - checks C: free space before every burst (cleans spools if low)
  - probes T: writability and waits for the flapping mount/token
  - runs parallel_tarball_to_terabox_sec1000.py in short single-thread bursts
    with a repo size cap so one big spool cannot fill the disk
  - stops cleanly on budget end, T: staying unwritable, or disk pressure

Run:
    python scripts/sec1000_t_guarded_loop.py --total-seconds 3600
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "brain" / "data" / "empire_batch_sec1000_t_tarballs.json"
ROOT_T = Path(r"T:\OKTIMAS_REPOS_SEC1000")
TEMP = Path(os.environ.get("TEMP") or os.environ.get("TMP") or r"C:\Users\Ibm\AppData\Local\Temp")


def free_mb() -> float:
    try:
        return shutil.disk_usage("C:\\").free / 1048576.0
    except OSError:
        return 0.0


def clean_spools(min_age_s: int = 0) -> tuple[int, float, int]:
    """Delete rclone-spool* files from %TEMP%. Returns (deleted, freed_mb, skipped)."""
    now = time.time()
    deleted = skipped = 0
    freed = 0
    try:
        entries = list(os.scandir(TEMP))
    except OSError:
        return 0, 0.0, 0
    for e in entries:
        if "rclone-spool" not in e.name.lower():
            continue
        try:
            st = e.stat()
            if (now - st.st_mtime) < min_age_s:
                skipped += 1
                continue
            os.remove(e.path)
            deleted += 1
            freed += st.st_size
        except OSError:
            skipped += 1
    return deleted, freed / 1048576.0, skipped


def probe_t_writable() -> bool:
    probe = ROOT_T / "_probe_write.bin"
    try:
        probe.write_bytes(b"ok")
        try:
            probe.unlink()
        except OSError:
            pass
        return True
    except OSError:
        return False


def ledger_counts() -> tuple[int, int]:
    try:
        rows = json.loads(LEDGER.read_text(encoding="utf-8")).get("rows", {})
    except Exception:
        return 0, 0
    up = sum(1 for v in rows.values() if isinstance(v, dict) and v.get("state") == "uploaded")
    fl = sum(1 for v in rows.values() if isinstance(v, dict) and v.get("state") == "failed")
    return up, fl


def stamp() -> str:
    return time.strftime("%H:%M:%S")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--total-seconds", type=int, default=3600)
    ap.add_argument("--burst-seconds", type=int, default=420)
    ap.add_argument("--per-repo-timeout", type=int, default=300)
    ap.add_argument("--threads", type=int, default=1)
    ap.add_argument("--max-size-mb", type=float, default=1200)
    ap.add_argument("--min-free-mb", type=float, default=2200)
    ap.add_argument("--wait-sleep", type=int, default=30)
    ap.add_argument("--max-wait-min", type=int, default=25)
    args = ap.parse_args()

    deadline = time.time() + args.total_seconds
    up, fl = ledger_counts()
    print("%s [guard] start · ledger uploaded=%d failed=%d · C free %.0f MB" % (
        stamp(), up, fl, free_mb()), flush=True)

    while time.time() < deadline:
        if free_mb() < args.min_free_mb:
            d, fr, sk = clean_spools(0)
            print("%s [guard] C low — cleaned %d spools (%.0f MB), skipped %d locked, free now %.0f MB" % (
                stamp(), d, fr, sk, free_mb()), flush=True)
            if free_mb() < args.min_free_mb:
                print("%s [guard] C: still below min-free %.0f MB — stopping cleanly" % (
                    stamp(), args.min_free_mb), flush=True)
                break

        if not probe_t_writable():
            print("%s [guard] T: not writable — waiting for token/mount" % stamp(), flush=True)
            waited = 0
            recovered = False
            while time.time() < deadline and waited < args.max_wait_min * 60:
                time.sleep(args.wait_sleep)
                waited += args.wait_sleep
                if probe_t_writable():
                    recovered = True
                    break
            if not recovered:
                print("%s [guard] T: stayed unwritable — stopping cleanly" % stamp(), flush=True)
                break
            print("%s [guard] T: writable again after ~%ds" % (stamp(), waited), flush=True)

        budget = int(min(args.burst_seconds, deadline - time.time()))
        if budget < 30:
            break
        cmd = [
            sys.executable, "-u", "scripts/parallel_tarball_to_terabox_sec1000.py",
            "--max-seconds", str(budget),
            "--threads", str(args.threads),
            "--per-repo-timeout", str(args.per_repo_timeout),
            "--max-size-mb", str(args.max_size_mb),
        ]
        print("%s [guard] burst %ds · threads %d · per-repo %ds · cap %.0f MB" % (
            stamp(), budget, args.threads, args.per_repo_timeout, args.max_size_mb), flush=True)
        try:
            subprocess.run(cmd, cwd=str(ROOT))
        except Exception as exc:  # noqa: BLE001
            print("%s [guard] burst crashed: %s: %s" % (stamp(), type(exc).__name__, exc), flush=True)

        d, fr, sk = clean_spools(0)
        up, fl = ledger_counts()
        print("%s [guard] after burst: cleaned %d spools (%.0f MB), skipped %d · C free %.0f MB · "
              "ledger uploaded=%d failed=%d" % (
                  stamp(), d, fr, sk, free_mb(), up, fl), flush=True)

    d, fr, sk = clean_spools(0)
    up, fl = ledger_counts()
    print("%s [guard] done · ledger uploaded=%d failed=%d · C free %.0f MB" % (
        stamp(), up, fl, free_mb()), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
