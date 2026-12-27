"""Change the TeraBox Drive bandwidth-limit setting and restart the mount.

Usage: bwlimit_test.py <mbps>
Prints the resulting rclone --bwlimit flag, then uploads a 100MB test file
to T:/_okt_speedtest.bin and reports MB/s.
"""
import json, os, subprocess, sys, time

sys.path.insert(0, "D:/_move_logs")
from tmove import *

APPDATA = os.environ["APPDATA"]
SET = os.path.join(APPDATA, "dev.teraboxdrive.app", "data", "settings.json")
LOG = "D:/_move_logs/bwlimit.log"


def log2(m):
    print(m, flush=True)
    log(LOG, m)


def rclone_cmdline():
    ps = "Get-CimInstance Win32_Process -Filter \"Name='rclone.exe'\" | ForEach-Object { $_.CommandLine }"
    r = subprocess.run(["powershell.exe", "-NoProfile", "-Command", ps], capture_output=True, text=True)
    return r.stdout.strip()


mbps = int(sys.argv[1])
s = json.loads(open(SET, encoding="utf-8").read())
log2("old bandwidthLimitMbps=%s" % s.get("bandwidthLimitMbps"))
s["bandwidthLimitMbps"] = mbps
open(SET, "w", encoding="utf-8").write(json.dumps(s, indent=1))
log2("new bandwidthLimitMbps=%s" % mbps)

for img in ("terabox-drive.exe", "tbx-core.exe", "rclone.exe"):
    subprocess.run(["taskkill", "/IM", img, "/F"], capture_output=True)
time.sleep(4)
subprocess.Popen([APP], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=0x00000008)
time.sleep(40)
cmd = rclone_cmdline()
log2("rclone cmd: %s" % (cmd[:600] if cmd else "(none)"))
log2("T free = %d" % t_free())
if t_free() <= 0:
    log2("mount down after restart")
    sys.exit(1)

# speed test: write 100MB test file
tf = "D:/_move_logs/speedtest.bin"
with open(tf, "wb") as f:
    chunk = os.urandom(1024 * 1024)
    for _ in range(100):
        f.write(chunk)
t0 = time.time()
tp = "T:/_okt_speedtest.bin"
copy_to_t(tf, tp, LOG)
t1 = time.time()
ok = wait_size(tp, 100 * 1024 * 1024, 1200, 2)
t2 = time.time()
log2("upload 100MB: write=%.1fs wait=%.1fs total=%.1fs ok=%s -> %.2f MB/s" % (t1 - t0, t2 - t1, t2 - t0, ok, 100.0 / (t2 - t0)))
try:
    os.remove(tf)
except OSError:
    pass
try:
    os.remove(tp)
except OSError:
    pass
