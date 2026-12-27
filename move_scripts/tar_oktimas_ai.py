import os, sys, tarfile, time, hashlib
sys.path.insert(0, "D:/_move_logs")
from tmove import *

SRC = "C:/Users/Ibm/OneDrive/Desktop/OKtimas_AI"
DST = "T:/OKTIMAS_FROM_CD/C"
NAME = "OKtimas_AI_FULL_20261224.tar.gz"
TMP = "C:/Users/Ibm/AppData/Local/Temp/oktimas_ai_full.tar.gz"
LOG = "D:/_move_logs/tar_oktimas_ai.log"
log(LOG, "START")

try:
    os.makedirs(DST, exist_ok=True)
except OSError as e:
    log(LOG, "mkdir err %s" % e)

t0 = time.time()
with tarfile.open(TMP, "w:gz", compresslevel=4) as tf:
    tf.add(SRC, arcname="OKtimas_AI")
size = os.path.getsize(TMP)
log(LOG, "tar built %.2fGB in %.0fs" % (size / 1e9, time.time() - t0))

tp = DST + "/" + NAME
ok = False
for attempt in range(1, 4):
    try:
        if c_free() < size + 1024**3:
            f = clean_spool(); log(LOG, "spool clean %.0fMB" % (f/1e6))
        copy_to_t(TMP, tp, LOG, size)
        if not wait_size(tp, size, 1800):
            log(LOG, "attempt %d size timeout" % attempt); continue
        # magic check
        with open(tp, "rb") as fh:
            magic = fh.read(2)
        if magic != b"\x1f\x8b":
            log(LOG, "attempt %d bad magic %r" % (attempt, magic)); continue
        ok = True
        break
    except OSError as e:
        log(LOG, "attempt %d err %s -> restart mount" % (attempt, e))
        restart_mount(LOG)

if ok:
    log(LOG, "DONE %s on T: (%.2fGB) source kept on C:" % (NAME, size/1e9))
else:
    log(LOG, "FAIL %s" % NAME)
try:
    os.remove(TMP)
except OSError:
    pass
log(LOG, "END")
EOF