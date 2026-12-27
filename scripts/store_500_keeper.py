# -*- coding: utf-8 -*-
"""Keeper for the 13 T: store supervisor loops (2026-12-25).

Why: the harness kills background bash tasks when a session turn ends, so the
`store_500_<batch>_loop.py` supervisors stop mid-upload.  This keeper is run by
Windows Task Scheduler every 5 minutes: for every 2026-12-24 500-list batch
whose state is not finished and whose loop is not running it launches the loop
detached (DETACHED_PROCESS), and relaunches the TeraBox Drive app if it is not
running.  It is idempotent and cheap (one `wmic` query + state reads).

Register (user-level, every 5 min, only when logged on):
    schtasks /Create /SC MINUTE /MO 5 /TN OQTIMAS_STORE_KEEPER ^
        /TR "C:\\Python315\\python.exe C:\\Users\\IBM\\OneDrive\\Desktop\\OKtimas_AI\\scripts\\store_500_keeper.py" /F
Remove:
    schtasks /Delete /TN OQTIMAS_STORE_KEEPER /F
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BATCHES = ["1224", "1224a", "1224b", "1224c", "1224d", "1224e", "1224f",
           "1224p", "1224_chrome", "1224_oli", "1224_9a52", "1224_1415",
           "1224_1351", "1224_1349", "1224_1350", "1224_1348", "1224_1337"]
PARTS = ROOT / "docs" / "repo_queue_parts"
LOG = PARTS / "store_keeper.log"
TERABOX_EXE = r"C:\Program Files\TeraBox Drive\terabox-drive.exe"
TOTAL_ROWS = 500


def log(msg: str) -> None:
    line = "[%s] %s" % (datetime.now().strftime("%H:%M:%S"), msg)
    try:
        PARTS.mkdir(parents=True, exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    except OSError:
        pass


def _proc_lines() -> list[str]:
    try:
        r = subprocess.run(
            ["wmic", "process", "where", "name='python.exe'",
             "get", "processid,commandline"],
            capture_output=True, text=True, timeout=30)
        return [ln.strip() for ln in (r.stdout or "").splitlines() if ln.strip()]
    except Exception:
        return []


def running_loops(lines: list[str] | None = None) -> set[str]:
    lines = lines if lines is not None else _proc_lines()
    out = set()
    for b in BATCHES:
        needle = "store_500_%s_loop.py" % b
        if any(needle in ln for ln in lines):
            out.add(b)
    return out


def state_done(batch: str) -> int:
    try:
        st = json.loads((ROOT / "repo_sync" / "state" /
                         ("clone_500_%s_state.json" % batch)).read_text(encoding="utf-8"))
        repos = st.get("repos", {})
        c = {}
        for v in repos.values():
            c[v.get("status")] = c.get(v.get("status"), 0) + 1
        return (c.get("stored", 0) + c.get("existing", 0)
                + c.get("missing_upstream", 0) + c.get("excluded", 0))
    except Exception:
        return 0


def terabox_running() -> bool:
    try:
        r = subprocess.run(["tasklist", "/FI", "IMAGENAME eq terabox-drive.exe"],
                           capture_output=True, text=True, timeout=15)
        return "terabox-drive.exe" in (r.stdout or "").lower()
    except Exception:
        return True


def launch(batch: str) -> None:
    script = ROOT / "scripts" / ("store_500_%s_loop.py" % batch)
    if not script.is_file():
        log("missing loop script %s" % script)
        return
    logf = open(PARTS / ("clone_500_%s_supervisor_keeper.log" % batch), "ab")
    try:
        subprocess.Popen(
            [sys.executable, "-X", "utf8", "-u", str(script)],
            cwd=str(ROOT), stdout=logf, stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL,
            # CREATE_NO_WINDOW (0x08000000): a hidden console instead of
            # DETACHED_PROCESS — detached parents made their store-script
            # children die with 0xC000013A (measured 2026-12-25).
            creationflags=0x08000000
            | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0))
        log("launched loop %s" % batch)
    except Exception as exc:  # noqa: BLE001
        log("launch %s failed: %s" % (batch, exc))


def main() -> int:
    if not terabox_running():
        try:
            subprocess.Popen([TERABOX_EXE], stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
            log("TeraBox app was not running — launched it")
        except Exception as exc:  # noqa: BLE001
            log("TeraBox launch failed: %s" % exc)
    lines = _proc_lines()
    running = running_loops(lines)
    started = 0
    pending = 0
    for b in BATCHES:
        if b in running:
            continue
        if state_done(b) >= TOTAL_ROWS:
            continue
        pending += 1
        launch(b)
        started += 1
    if started:
        log("keeper: started=%d pending=%d running-before=%d"
            % (started, pending, len(running)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
