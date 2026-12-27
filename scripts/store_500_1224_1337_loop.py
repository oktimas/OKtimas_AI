# -*- coding: utf-8 -*-
"""Supervisor loop for `store_500_1224_1337_v2.py` — resumes until all 500 are stored.

Why: T: is a TeraBox FUSE-rclone mount that occasionally vanishes and restarts
(observed 2026-12-23/24). The v2 driver stores local→T copies and stops cleanly
when the mount drops. This loop waits for the mount (and relaunches the TeraBox
Drive app if its process is gone), runs the driver again, records every cycle,
and stops only when all 500 rows are stored/existing in the state ledger.

Usage: python -X utf8 -u scripts/store_500_1224_1337_loop.py
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STORE_SCRIPT = ROOT / "scripts" / "store_500_1224_1337_v2.py"
STATE_FILE = ROOT / "repo_sync" / "state" / "clone_500_1224_1337_state.json"
LOG_FILE = ROOT / "docs" / "repo_queue_parts" / "clone_500_1224_1337_supervisor.log"
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_500_1224_1337.txt"
TERABOX_EXE = r"C:\Program Files\TeraBox Drive\terabox-drive.exe"
TOTAL = 500


def app_running() -> bool:
    try:
        r = subprocess.run(
            ["tasklist", "/FI", "IMAGENAME eq terabox-drive.exe"],
            capture_output=True, text=True, timeout=15)
        return "terabox-drive.exe" in (r.stdout or "").lower()
    except Exception:
        return True  # don't spam launches if we cannot tell


def launch_app() -> None:
    try:
        subprocess.Popen([TERABOX_EXE], stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
    except Exception as exc:  # noqa: BLE001
        log("TeraBox app launch failed: %s" % exc)


def log(msg: str) -> None:
    line = "[%s] %s" % (datetime.now().strftime("%H:%M:%S"), msg)
    print(line, flush=True)
    try:
        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(LOG_FILE, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    except OSError:
        pass


def state_counts() -> dict:
    try:
        st = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        repos = st.get("repos", {})
        stored = sum(1 for v in repos.values() if v.get("status") == "stored")
        existing = sum(1 for v in repos.values() if v.get("status") == "existing")
        failed = sum(1 for v in repos.values() if v.get("status") == "failed")
        missing = sum(1 for v in repos.values() if v.get("status") == "missing_upstream")
        excluded = sum(1 for v in repos.values() if v.get("status") == "excluded")
        return {"stored": stored, "existing": existing, "failed": failed,
                "missing_upstream": missing, "excluded": excluded,
                "done": stored + existing + missing + excluded}
    except Exception:
        return {"stored": 0, "existing": 0, "failed": 0, "missing_upstream": 0,
                "excluded": 0, "done": 0}


def t_ready() -> bool:
    try:
        return os.path.isdir("T:/")
    except OSError:
        return False


def _pid_alive(pid: int) -> bool:
    try:
        r = subprocess.run(["tasklist", "/FI", "PID eq %d" % pid, "/NH"],
                           capture_output=True, text=True, timeout=15)
        return str(pid) in (r.stdout or "")
    except Exception:
        return False


def main() -> int:
    log("SUPERVISOR start — total=%d" % TOTAL)
    # An earlier driver (pid 6508, started 14:45) may still be running. Wait
    # for it to exit before launching a new cycle so two drivers never race.
    for existing_pid in ():
        if _pid_alive(existing_pid):
            log("waiting for existing store driver pid %d to finish..." % existing_pid)
            while _pid_alive(existing_pid):
                time.sleep(30)
            log("existing driver pid %d exited" % existing_pid)
    cycle = 0
    stall = 0
    while True:
        cycle += 1
        before = state_counts()
        if before["done"] >= TOTAL:
            log("ALL DONE: %s" % before)
            return 0
        # wait for T: mount (logged every ~minute; relaunch app if it died)
        waited = 0
        while not t_ready():
            if waited % 30 == 0:
                log("waiting for T: mount (cycle %d, done=%d/%d)"
                    % (cycle, before["done"], TOTAL))
                if waited >= 20 and not app_running():
                    log("TeraBox app not running — launching it")
                    launch_app()
            time.sleep(5)
            waited += 5
        if waited:
            log("T: mount ready after %ss" % waited)
        log("cycle %d start: %s" % (cycle, before))
        cyc_log = ROOT / "docs" / "repo_queue_parts" / "clone_500_1224_1337_supervisor_out.log"
        cyc_log.parent.mkdir(parents=True, exist_ok=True)
        with open(cyc_log, "a", encoding="utf-8") as out:
            out.write("\n=== CYCLE %d %s ===\n" % (cycle, datetime.now().isoformat(timespec="seconds")))
            out.flush()
            try:
                rc = subprocess.call(
                    [sys.executable, "-X", "utf8", "-u", str(STORE_SCRIPT),
                     "--max-seconds", "0", "--workers", "3",
                     "--max-bytes", "8000000000"],
                    cwd=str(ROOT), stdout=out, stderr=subprocess.STDOUT)
            except Exception as exc:  # noqa: BLE001
                rc = -1
                log("cycle %d spawn error: %s" % (cycle, exc))
        after = state_counts()
        log("cycle %d exit rc=%s: %s" % (cycle, rc, after))
        if after["done"] >= TOTAL:
            log("ALL DONE: %s" % after)
            return 0
        progressed = after["done"] > before["done"]
        if progressed:
            stall = 0
            time.sleep(2)
        else:
            stall += 1
            backoff = min(60, 10 * stall)
            log("no progress this cycle (stall=%d) — waiting %ss" % (stall, backoff))
            time.sleep(backoff)
        if cycle >= 200:
            log("STOP: cycle cap reached; state=%s" % after)
            return 1


if __name__ == "__main__":
    raise SystemExit(main())
