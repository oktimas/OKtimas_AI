# -*- coding: utf-8 -*-
"""Waiter: exits when the 500_1224d T: storage reaches 500/500 or supervisor dies.

Usage: python scripts/wait_500_1224d_done.py <supervisor_pid> [max_seconds] [quiet_secs]
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATE = ROOT / "repo_sync" / "state" / "clone_500_1224d_state.json"
SUP_PID = int(sys.argv[1]) if len(sys.argv) > 1 else 0
TOTAL = 500
MAX_SECONDS = int(sys.argv[2]) if len(sys.argv) > 2 else 8 * 3600
QUIET = int(sys.argv[3]) if len(sys.argv) > 3 else 60


def counts():
    try:
        st = json.loads(STATE.read_text(encoding="utf-8"))
        repos = st.get("repos", {})
        c = {}
        for v in repos.values():
            s = v.get("status", "?")
            c[s] = c.get(s, 0) + 1
        done = c.get("stored", 0) + c.get("existing", 0) + c.get("missing_upstream", 0)
        return done, c
    except Exception:
        return 0, {}


def pid_alive(pid: int) -> bool:
    if pid <= 0:
        return True
    try:
        r = subprocess.run(["tasklist", "/FI", "PID eq %d" % pid],
                           capture_output=True, text=True, timeout=20)
        return str(pid) in (r.stdout or "")
    except Exception:
        return True


def main() -> int:
    started = time.time()
    last_log = 0
    while True:
        done, c = counts()
        if done >= TOTAL:
            print("[%s] ALL_DONE: %s" % (datetime.now().strftime("%H:%M:%S"), c), flush=True)
            return 0
        elapsed = time.time() - started
        if elapsed > MAX_SECONDS:
            print("TIMEOUT after %ds: %s" % (elapsed, c), flush=True)
            return 2
        if not pid_alive(SUP_PID):
            print("SUPERVISOR_DIED pid=%d state=%s" % (SUP_PID, c), flush=True)
            return 1
        if elapsed - last_log >= QUIET:
            last_log = elapsed
            print("[%s] progress done=%d/%d %s" % (datetime.now().strftime("%H:%M:%S"), done, TOTAL, c), flush=True)
        time.sleep(15)


if __name__ == "__main__":
    raise SystemExit(main())
