# -*- coding: utf-8 -*-
"""Auto-supervisor for 500_1224_wh1 T: storage (unique namespace).

T: is a TeraBox FUSE-rclone mount that drops under load. This loop:
  1. checks the state ledger (stored + existing + unavailable)
  2. safely checks whether T: is ready (via a short-timeout child, so a hung
     FUSE syscall can never block the supervisor)
  3. relaunches terabox-drive.exe if its process is gone
  4. runs `store_500_1224_wh1_v2.py` (resumable) with output appended to a file
  5. repeats until all 500 rows are accounted for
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
STATE = ROOT / "repo_sync" / "state" / "clone_500_1224_wh1_state.json"
DRIVER = ROOT / "scripts" / "store_500_1224_wh1_v2.py"
LOG_FILE = ROOT / "docs" / "repo_queue_parts" / "clone_500_1224_wh1_supervisor.log"
OUT_FILE = ROOT / "docs" / "repo_queue_parts" / "clone_500_1224_wh1_supervisor_out.log"
TERABOX_EXE = r"C:\Program Files\TeraBox Drive\terabox-drive.exe"
TOTAL = 500


def log(msg: str) -> None:
    line = "[%s] %s" % (datetime.now().strftime("%H:%M:%S"), msg)
    print(line, flush=True)
    try:
        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(LOG_FILE, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    except OSError:
        pass


def counts() -> tuple[int, int, dict]:
    try:
        st = json.loads(STATE.read_text(encoding="utf-8"))
        repos = st.get("repos", {})
        c: dict[str, int] = {}
        for v in repos.values():
            s = v.get("status", "?")
            c[s] = c.get(s, 0) + 1
        done = c.get("stored", 0) + c.get("existing", 0)
        return done, c.get("unavailable", 0), c
    except Exception:
        return 0, 0, {}


def t_ready_safe() -> bool:
    """Check T: via a child process with timeout (FUSE calls can hang)."""
    code = ("import os,sys; sys.exit(0 if (os.path.isdir('T:/') and "
            "os.path.isdir('T:/OKTIMAS_REPOS_500_1224_wh1')) else 1)")
    try:
        r = subprocess.run([sys.executable, "-c", code], timeout=12,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return r.returncode == 0
    except Exception:
        return False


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
        log("launched TeraBox Drive app")
    except Exception as exc:  # noqa: BLE001
        log("app launch failed: %s" % exc)


def main() -> int:
    log("SUPERVISOR wh1 start")
    cycle = 0
    stall = 0
    while True:
        cycle += 1
        done, unavail, c = counts()
        if done + unavail >= TOTAL:
            log("ALL DONE: %s" % c)
            return 0
        waited = 0
        while not t_ready_safe():
            if waited % 30 == 0:
                log("waiting T: (cycle %d done=%d/%d unavail=%d)"
                    % (cycle, done, TOTAL, unavail))
                if waited >= 15 and not app_running():
                    launch_app()
            time.sleep(5)
            waited += 5
        if waited:
            log("T: ready after %ss" % waited)
        log("cycle %d start: done=%d unavail=%d %s" % (cycle, done, unavail, c))
        OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(OUT_FILE, "a", encoding="utf-8") as out:
            out.write("\n=== CYCLE %d %s ===\n" % (cycle, datetime.now().isoformat(timespec="seconds")))
            out.flush()
            try:
                rc = subprocess.call(
                    [sys.executable, "-X", "utf8", "-u", str(DRIVER),
                     "--workers", "3", "--per-repo-timeout", "700"],
                    cwd=str(ROOT), stdout=out, stderr=subprocess.STDOUT)
            except Exception as exc:  # noqa: BLE001
                rc = -1
                log("spawn error: %s" % exc)
        ndone, nunavail, nc = counts()
        log("cycle %d exit rc=%s done=%d unavail=%d %s" % (cycle, rc, ndone, nunavail, nc))
        if ndone + nunavail >= TOTAL:
            log("ALL DONE: %s" % nc)
            return 0
        if ndone > done:
            stall = 0
            time.sleep(2)
        else:
            stall += 1
            backoff = min(60, 10 * stall)
            log("no progress (stall=%d) wait %ss" % (stall, backoff))
            time.sleep(backoff)
        if cycle >= 300:
            log("STOP: cycle cap; state=%s" % nc)
            return 1


if __name__ == "__main__":
    raise SystemExit(main())
