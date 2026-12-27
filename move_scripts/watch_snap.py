"""Wait for the running auto_move worker to finish 'tar built', then replace it
with a fresh worker that loads the fixed code and uploads the existing tar."""
import os, subprocess, time

LOG = "D:/_move_logs/auto_move.log"
LOCK = "D:/_move_logs/auto_move.lock"
TMP = "D:/_move_logs/oktimas_ai_snap_tmp.tar.gz"
WLOG = "D:/_move_logs/watch_snap.log"


def w(msg):
    with open(WLOG, "a", encoding="utf-8") as f:
        f.write("%s %s\n" % (time.strftime("%H:%M:%S"), msg))


def last_built_flag():
    try:
        lines = open(LOG, encoding="utf-8", errors="replace").read().splitlines()[-6:]
    except OSError:
        return False
    return any("tar built" in l for l in lines)


w("watcher start")
deadline = time.time() + 3600
while time.time() < deadline:
    if last_built_flag() and os.path.exists(TMP) and os.path.getsize(TMP) > 100000000:
        old = None
        try:
            old = int(open(LOCK).read().strip())
        except Exception:
            pass
        w("tar built detected, old pid=%s size=%d" % (old, os.path.getsize(TMP)))
        if old:
            subprocess.run(["taskkill", "/PID", str(old), "/F"], capture_output=True)
        time.sleep(3)
        try:
            os.remove(LOCK)
        except OSError:
            pass
        subprocess.Popen(["C:/Python315/pythonw.exe", "-X", "utf8", "-u",
                          "D:/_move_logs/auto_move.py"])
        w("new worker started")
        break
    time.sleep(5)
else:
    w("watcher timeout")
