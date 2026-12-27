# -*- coding: utf-8 -*-
"""Leader watcher: wait for auto_DONE.flag, run finish_small + verify, retry verify until OK."""
import os, subprocess, time, sys

LOGS = "D:/_move_logs"
PY = r"C:\Python315\python.exe"
FLAG = LOGS + "/auto_DONE.flag"
OUT = LOGS + "/post_done.log"
OKFLAG = LOGS + "/post_DONE_OK.flag"

def log(m):
    with open(OUT, "a", encoding="utf-8") as f:
        f.write("%s %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), m))

log("leader watcher started")
deadline = time.time() + 48*3600
while time.time() < deadline:
    if os.path.exists(FLAG):
        log("auto_DONE.flag found")
        break
    time.sleep(60)
else:
    log("timeout waiting for auto_DONE.flag")
    sys.exit(1)

log("running finish_small.py")
try:
    r = subprocess.run([PY, "-X", "utf8", "-u", LOGS + "/finish_small.py"],
                       capture_output=True, text=True, timeout=7200, cwd=LOGS)
    log("finish_small rc=%d" % r.returncode)
    log("finish_small stdout:\n" + (r.stdout or "")[-4000:])
    if r.stderr:
        log("finish_small stderr:\n" + r.stderr[-2000:])
except Exception as e:
    log("finish_small exception: %s" % e)

def run_verify():
    r2 = subprocess.run([PY, "-X", "utf8", "-u", LOGS + "/verify_t.py"],
                        capture_output=True, text=True, timeout=900, cwd=LOGS)
    out = (r2.stdout or "")
    log("verify_t rc=%d" % r2.returncode)
    log("verify_t stdout:\n" + out[-8000:])
    if r2.stderr:
        log("verify_t stderr:\n" + r2.stderr[-2000:])
    return "ALL ROOTS OK: True" in out

for attempt in range(1, 25):
    log("verify attempt %d" % attempt)
    try:
        if run_verify():
            with open(OKFLAG, "w", encoding="utf-8") as f:
                f.write(time.strftime("%Y-%m-%d %H:%M:%S") + " ALL ROOTS OK: True\n")
            log("=== ALL ROOTS OK: True (attempt %d) ===" % attempt)
            break
    except Exception as e:
        log("verify exception: %s" % e)
    time.sleep(300)
else:
    log("verify did not pass after 24 attempts")
log("leader watcher done")
