"""Runs after auto_move writes auto_DONE.flag: moves small leftovers + final verify.

Safe to run repeatedly. Writes D:/_move_logs/finish_all.done when everything passed.
"""
import os
import subprocess
import sys
import time

LOGS = "D:/_move_logs"
PY = r"C:\Python315\python.exe"
DONE = LOGS + "/auto_DONE.flag"
OUT = LOGS + "/finish_after.log"


def log(m):
    with open(OUT, "a", encoding="utf-8") as f:
        f.write("%s %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), m))


if not os.path.exists(DONE):
    raise SystemExit(0)
if os.path.exists(LOGS + "/finish_all.done"):
    raise SystemExit(0)

rc = subprocess.call([PY, "-X", "utf8", "-u", LOGS + "/finish_small.py"])
log("finish_small rc=%d" % rc)
if rc == 0:
    r = subprocess.run([PY, "-X", "utf8", "-u", LOGS + "/verify_t.py"],
                       capture_output=True, text=True)
    report = (r.stdout or "") + (r.stderr or "")
    with open(LOGS + "/final_verify.txt", "w", encoding="utf-8") as f:
        f.write(report)
    log("verify rc=%d all_ok=%s" % (r.returncode, "ALL ROOTS OK: True" in report))
    if "ALL ROOTS OK: True" in report:
        open(LOGS + "/finish_all.done", "w").write(time.strftime("%Y-%m-%d %H:%M:%S") + " ok\n")
