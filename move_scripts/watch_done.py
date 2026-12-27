# -*- coding: utf-8 -*-
"""Wait for auto_DONE.flag, then run finish_small.py and verify_t.py."""
import os, subprocess, time, sys

LOGS = "D:/_move_logs"
PY = r"C:\Python315\python.exe"
FLAG = LOGS + "/auto_DONE.flag"
OUT = LOGS + "/post_done.log"

def log(m):
    with open(OUT, "a", encoding="utf-8") as f:
        f.write("%s %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), m))

log("watcher started")
# wait up to 24h
deadline = time.time() + 24*3600
while time.time() < deadline:
    if os.path.exists(FLAG):
        log("auto_DONE.flag found")
        break
    time.sleep(60)
else:
    log("timeout waiting for flag")
    sys.exit(1)

# run finish_small
log("running finish_small.py")
r = subprocess.run([PY, "-X", "utf8", "-u", LOGS + "/finish_small.py"],
                   capture_output=True, text=True, timeout=7200, cwd=LOGS)
log("finish_small rc=%d" % r.returncode)
log("finish_small stdout:\n" + (r.stdout or "")[-4000:])
if r.stderr:
    log("finish_small stderr:\n" + r.stderr[-2000:])

# run verify_t
log("running verify_t.py")
r2 = subprocess.run([PY, "-X", "utf8", "-u", LOGS + "/verify_t.py"],
                    capture_output=True, text=True, timeout=600, cwd=LOGS)
log("verify_t rc=%d" % r2.returncode)
log("verify_t stdout:\n" + (r2.stdout or "")[-6000:])
if r2.stderr:
    log("verify_t stderr:\n" + r2.stderr[-2000:])
log("watcher done")
