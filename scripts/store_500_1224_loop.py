# -*- coding: utf-8 -*-
"""Supervisor loop for `store_500_1224_v2.py` — resumes until all 500 are stored.

Why: T: is a TeraBox FUSE-rclone mount that occasionally vanishes and restarts
(observed 2026-12-23/24). The v2 driver stores local→T copies and stops cleanly
when the mount drops. This loop waits for the mount (and relaunches the TeraBox
Drive app if its process is gone), runs the driver again, records every cycle,
and stops only when all 500 rows are stored/existing in the state ledger.

Usage: python -X utf8 -u scripts/store_500_1224_loop.py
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
STORE_SCRIPT = ROOT / "scripts" / "store_500_1224_v2.py"
STATE_FILE = ROOT / "repo_sync" / "state" / "clone_500_1224_state.json"
LOG_FILE = ROOT / "docs" / "repo_queue_parts" / "clone_500_1224_supervisor.log"
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_500_1224.txt"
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


def _my_slugs() -> set:
    out = set()
    try:
        for line in LIST_FILE.read_text(encoding="utf-8-sig", errors="replace").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                parts = line.split("|")
                if len(parts) >= 2 and "/" in parts[1]:
                    out.add(parts[1].strip().lower())
    except Exception:
        pass
    return out


def state_counts() -> dict:
    try:
        st = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        repos = st.get("repos", {})
        allowed = _my_slugs()
        vals = [v for k, v in repos.items() if not allowed or k in allowed]
        stored = sum(1 for v in vals if v.get("status") == "stored")
        existing = sum(1 for v in vals if v.get("status") == "existing")
        excluded = sum(1 for v in vals if v.get("status") == "excluded")
        missing_up = sum(1 for v in vals if v.get("status") == "missing_upstream")
        failed = sum(1 for v in vals if v.get("status") == "failed")
        return {"stored": stored, "existing": existing, "failed": failed,
                "excluded": excluded, "missing_upstream": missing_up,
                "done": stored + existing + excluded + missing_up}
    except Exception:
        return {"stored": 0, "existing": 0, "failed": 0, "excluded": 0,
                "missing_upstream": 0, "done": 0}


def t_ready() -> bool:
    try:
        return os.path.isdir("T:/") and os.path.isdir("T:/OKTIMAS_REPOS_500_1224")
    except OSError:
        return False


def main() -> int:
    log("SUPERVISOR start — total=%d" % TOTAL)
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
        cyc_log = ROOT / "docs" / "repo_queue_parts" / "clone_500_1224_supervisor_out.log"
        cyc_log.parent.mkdir(parents=True, exist_ok=True)
        with open(cyc_log, "a", encoding="utf-8") as out:
            out.write("\n=== CYCLE %d %s ===\n" % (cycle, datetime.now().isoformat(timespec="seconds")))
            out.flush()
            try:
                rc = subprocess.call(
                    [sys.executable, "-X", "utf8", "-u", str(STORE_SCRIPT),
                     "--max-seconds", "0", "--workers", "1",
                     "--per-repo-timeout", "1800", "--max-bytes", "3500000000"],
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
