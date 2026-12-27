#!/usr/bin/env python3
"""Run the sec1000 USB snapshot workers for a bounded time, in one foreground call.

Why this exists: the CloudDrive mounts are unusable for git/writes, so the list
is being snapshotted onto the E: USB drive (codeload tarballs).  Sessions get
interrupted, so each call does a short bounded burst (default 200 s), workers
stop cleanly (`--max-seconds`), their ledgers are merged into the main ledger,
and the next call resumes where this one stopped.

E: read operations like `shutil.disk_usage` can take 30+ s right now, so the
workers use a self-tracked byte budget (`--budget-mb`) instead of asking Windows
for free space, and this orchestrator never touches E: after launching workers.

Run: python scripts/run_sec1000_usb_workers.py [--seconds 200] [--workers 8]
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "brain" / "data"
WORKER = ROOT / "scripts" / "snapshot_batch_sec1000.py"
MAIN = DATA / "empire_batch_sec1000_clones.json"
PY = sys.executable
ROOT_E = r"E:\OKTIMAS_REPOS_SEC1000"


def seed_shard_ledgers(workers: int) -> None:
    """Copy already-completed rows from the main ledger into each shard ledger so
    a resumed worker skips them via its ledger instead of re-checking E:."""
    sys.path.insert(0, str(ROOT / "scripts"))
    import snapshot_batch_sec1000 as snap

    rows = snap.queue()
    main_rows = json.loads(MAIN.read_text(encoding="utf-8")).get("rows", {}) if MAIN.exists() else {}
    for i in range(workers):
        ledger_path = DATA / ("empire_batch_sec1000_clones_shardA%d.json" % i)
        existing = {}
        if ledger_path.exists():
            try:
                existing = json.loads(ledger_path.read_text(encoding="utf-8")).get("rows", {})
            except Exception:
                existing = {}
        for idx, row in enumerate(rows):
            if idx % workers != i:
                continue
            main_row = main_rows.get(str(row["num"]))
            if main_row and main_row.get("state") in ("snapshot", "cloned"):
                existing.setdefault(str(row["num"]), main_row)
        tmp = ledger_path.with_suffix(".seed.tmp")
        tmp.write_text(json.dumps({"rows": existing}, indent=1, ensure_ascii=False,
                                  sort_keys=True), encoding="utf-8")
        tmp.replace(ledger_path)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seconds", type=int, default=200)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--timeout", type=int, default=60)
    ap.add_argument("--total-budget-mb", type=float, default=12000.0,
                    help="total new-copy budget across all workers (~12 GB; leaves "
                         "~2 GB free on the 15 GB USB)")
    args = ap.parse_args()

    seed_shard_ledgers(args.workers)
    per_worker_budget = args.total_budget_mb / args.workers

    procs = []
    for i in range(args.workers):
        ledger = DATA / ("empire_batch_sec1000_clones_shardA%d.json" % i)
        log = DATA / ("_cloneE_s%d.log" % i)
        cmd = [PY, "-u", str(WORKER), "--root", ROOT_E, "--method", "snapshot",
               "--per-repo-timeout", str(args.timeout),
               "--shard", "%d/%d" % (i, args.workers),
               "--ledger", str(ledger),
               "--budget-mb", "%.0f" % per_worker_budget,
               "--max-seconds", str(max(20, args.seconds - 15))]
        log_handle = open(log, "wb")
        procs.append((i, subprocess.Popen(cmd, cwd=str(ROOT), stdout=log_handle,
                                          stderr=subprocess.STDOUT), log_handle))

    deadline = time.time() + args.seconds
    for i, proc, log_handle in procs:
        remaining = max(5, deadline - time.time())
        try:
            proc.wait(timeout=remaining)
        except subprocess.TimeoutExpired:
            proc.kill()
        log_handle.close()

    merge = ROOT / "scripts" / "merge_sec1000_clone_ledgers.py"
    subprocess.run([PY, str(merge)], cwd=str(ROOT), capture_output=True, text=True)

    rows = json.loads(MAIN.read_text(encoding="utf-8")).get("rows", {})
    counts: dict[str, int] = {}
    for r in rows.values():
        counts[r.get("state")] = counts.get(r.get("state"), 0) + 1
    print("burst %ds · workers %d · finished at %s" % (
        args.seconds, args.workers, datetime.now(timezone.utc).isoformat(timespec="seconds")))
    print("main ledger states: %s" % counts)
    return 0


if __name__ == "__main__":
    sys.exit(main())
