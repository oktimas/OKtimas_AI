#!/usr/bin/env python3
"""Supervisor for the 650d archive on the 1 TB TeraBox drive (T:).

The TeraBox `T:` mount comes and goes for minutes at a time (see
`repo911_t_watch.py`), and uploads fail intermittently.  This watcher keeps the
650d archive moving without manual babysitting:

    1. waits for T: to be present and writable (>= 2 GB free)
    2. runs the batch archive (`archive_clones_650d.py`) for repos whose source
       trees are still on disk
    3. runs the codeload fetch (`clone_missing_650d_to_t.py`) for the repos whose
       local clone was lost
    4. repeats failed batches (the scripts skip everything already `uploaded`)
    5. stops when every 650d slug has a verified archive on T:, or after
       `--max-rounds`

A lock file prevents two supervisors from running at once.  Register it with
Task Scheduler (or start detached) so it survives session restarts.

    python scripts/archive_650d_t_watch.py --once
    python scripts/archive_650d_t_watch.py --max-rounds 20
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
sys.path.insert(0, str(ROOT))

from brain import user_batch_650d as ub  # noqa: E402

PY = sys.executable
T = "T:/OKTIMAS_TARBALLS/650d"
LOCK = ROOT / "repo_sync" / "state" / "archive_650d_t.lock"
ST_BATCH = ROOT / "repo_sync" / "state" / "archive_650d_t.json"
ST_MISSING = ROOT / "repo_sync" / "state" / "archive_650d_t_missing.json"
LEDGER = ROOT / "repo_sync" / "state" / "clone_650d.json"


def _t_ready() -> bool:
    try:
        return Path(T).is_dir() and shutil.disk_usage("T:/").free > 2 * 1024**3
    except OSError:
        return False


def _progress() -> tuple[int, int, int]:
    """(total slugs, covered by T: archive state, covered with local source tree)."""
    total = len({r["slug"] for r in ub.repo_rows()})
    covered = set()
    for f in (ST_BATCH, ST_MISSING):
        try:
            d = json.loads(f.read_text(encoding="utf-8")).get("repos", {})
            covered |= {s for s, v in d.items() if v.get("status") == "uploaded"}
        except Exception:
            pass
    local = 0
    try:
        led = json.loads(LEDGER.read_text(encoding="utf-8")).get("repos", {})
        for s, r in led.items():
            if r.get("phase") == "source" and r.get("dir") and Path(r["dir"]).is_dir():
                local += 1
    except Exception:
        pass
    return total, len(covered), local


def _run(cmd: list[str], timeout: int = 4 * 3600) -> int:
    try:
        p = subprocess.run(cmd, cwd=str(ROOT), timeout=timeout)
        return p.returncode
    except subprocess.TimeoutExpired:
        return 124
    except Exception as exc:  # noqa: BLE001
        print("run error:", exc, flush=True)
        return 1


def _acquire_lock() -> bool:
    try:
        if LOCK.exists():
            age = time.time() - LOCK.stat().st_mtime
            pid = LOCK.read_text(encoding="utf-8").strip()
            # stale lock (older than 6h) or dead pid -> take over
            alive = False
            if pid.isdigit():
                try:
                    os.kill(int(pid), 0)
                    alive = True
                except OSError:
                    alive = False
            if alive and age < 6 * 3600:
                print(f"another watcher is running (pid {pid}) — exiting", flush=True)
                return False
        LOCK.parent.mkdir(parents=True, exist_ok=True)
        LOCK.write_text(str(os.getpid()), encoding="utf-8")
        return True
    except Exception:
        return True


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--max-rounds", type=int, default=30)
    ap.add_argument("--poll", type=int, default=30)
    ap.add_argument("--batch-size", type=int, default=10)
    args = ap.parse_args()

    if not _acquire_lock():
        return 0
    try:
        rounds = 0
        while rounds < args.max_rounds:
            total, covered, local = _progress()
            print(f"[{time.strftime('%H:%M:%S')}] progress: {covered}/{total} archived on T:"
                  f" | source trees on disk: {local}", flush=True)
            if covered >= total:
                print("ALL 650d REPOS ARCHIVED ON T: — done", flush=True)
                break
            if not _t_ready():
                print(f"[{time.strftime('%H:%M:%S')}] T: not ready — waiting {args.poll}s", flush=True)
                if args.once:
                    return 1
                time.sleep(args.poll)
                continue
            rounds += 1
            print(f"[{time.strftime('%H:%M:%S')}] round {rounds}: batch archive", flush=True)
            rc1 = _run([PY, str(ROOT / "scripts" / "archive_clones_650d.py"), "--phase", "all",
                        "--batch-size", str(args.batch_size), "--targets", T,
                        "--state-file", str(ST_BATCH)])
            print(f"  batch archive exit={rc1}", flush=True)
            if not _t_ready():
                if args.once:
                    break
                time.sleep(args.poll)
                continue
            print(f"[{time.strftime('%H:%M:%S')}] round {rounds}: codeload fetch", flush=True)
            rc2 = _run([PY, str(ROOT / "scripts" / "clone_missing_650d_to_t.py")])
            print(f"  codeload fetch exit={rc2}", flush=True)
            total, covered, local = _progress()
            print(f"[{time.strftime('%H:%M:%S')}] after round {rounds}: {covered}/{total}", flush=True)
            if covered >= total or args.once:
                break
            time.sleep(args.poll)
        total, covered, _ = _progress()
        print(f"watcher done: {covered}/{total} archived on T:", flush=True)
        return 0 if covered >= total else 1
    finally:
        try:
            LOCK.unlink(missing_ok=True)
        except Exception:
            pass


if __name__ == "__main__":
    sys.exit(main())
