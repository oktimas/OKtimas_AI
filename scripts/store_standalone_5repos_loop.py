# -*- coding: utf-8 -*-
"""Supervisor loop for store_standalone_5repos.py — waits for the vanishing T:
TeraBox mount and retries until all 5 tarballs are stored + verified.

Usage: python -X utf8 -u scripts/store_standalone_5repos_loop.py
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STORE_SCRIPT = ROOT / "scripts" / "store_standalone_5repos.py"
STATE_FILE = ROOT / "repo_sync" / "state" / "clone_standalone_5repos.json"
LOG_FILE = ROOT / "docs" / "repo_queue_parts" / "clone_standalone_5repos_supervisor.log"
TOTAL = 5
TERABOX_EXE = r"C:\Program Files\TeraBox Drive\terabox-drive.exe"


def log(msg: str) -> None:
    line = "[%s] %s" % (datetime.now().strftime("%H:%M:%S"), msg)
    print(line, flush=True)
    try:
        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(LOG_FILE, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    except OSError:
        pass


def app_running() -> bool:
    try:
        r = subprocess.run(["tasklist", "/FI", "IMAGENAME eq terabox-drive.exe"],
                           capture_output=True, text=True, timeout=15)
        return "terabox-drive.exe" in (r.stdout or "").lower()
    except Exception:
        return True


def launch_app() -> None:
    try:
        subprocess.Popen([TERABOX_EXE], stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
    except Exception as exc:  # noqa: BLE001
        log("TeraBox launch failed: %s" % exc)


def t_ready() -> bool:
    try:
        return Path("T:/").is_dir()
    except OSError:
        return False


def done_count() -> int:
    try:
        st = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        return sum(1 for v in (st.get("repos") or {}).values()
                   if v.get("status") == "stored")
    except Exception:
        return 0


def main() -> int:
    log("loop start (TOTAL=%d)" % TOTAL)
    stall = 0
    for cycle in range(1, 121):
        before = done_count()
        if before >= TOTAL:
            log("ALL DONE: %d/%d stored" % (before, TOTAL))
            return 0
        waited = 0
        while not t_ready():
            if waited == 0:
                log("waiting for T: mount (cycle %d, done=%d/%d)" % (cycle, before, TOTAL))
            if waited >= 20 and not app_running():
                log("TeraBox app not running — launching it")
                launch_app()
            time.sleep(5)
            waited += 5
            if waited >= 3600:
                log("waited 1h for T: — cycle continues")
                waited = 0
        if waited:
            log("T: mount ready after %ss" % waited)
        log("cycle %d start (stored=%d/%d)" % (cycle, before, TOTAL))
        rc = subprocess.call([sys.executable, "-X", "utf8", "-u", str(STORE_SCRIPT)],
                             cwd=str(ROOT))
        after = done_count()
        log("cycle %d exit rc=%s stored=%d/%d" % (cycle, rc, after, TOTAL))
        if after >= TOTAL:
            log("ALL DONE: %d/%d stored" % (after, TOTAL))
            return 0
        if after > before:
            stall = 0
            time.sleep(2)
        else:
            stall += 1
            backoff = min(60, 10 * stall)
            log("no progress (stall=%d) — waiting %ss" % (stall, backoff))
            time.sleep(backoff)
    log("STOP: cycle cap reached; stored=%d/%d" % (done_count(), TOTAL))
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
