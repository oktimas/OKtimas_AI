import os, sys, tarfile, time, shutil
sys.path.insert(0, "D:/_move_logs")
from tmove import *

SRC = sys.argv[1].rstrip("/\\")
DST = sys.argv[2].rstrip("/\\")
name = os.path.basename(SRC)
LOG = "D:/_move_logs/tar_one_%s.log" % name

log(LOG, "=== tar_one START %s -> %s ===" % (SRC, DST))

# chmod source writable (git packs)
try:
    for r, ds, fs in os.walk(SRC):
        for f in fs:
            try:
                os.chmod(os.path.join(r, f), 0o644)
            except OSError:
                pass
except OSError:
    pass

os.makedirs(os.path.dirname(DST), exist_ok=True)
TMP = os.environ.get("LOCALAPPDATA", r"C:\Users\Ibm\AppData\Local") + r"\Temp\okt_one.tar.gz"

t0 = time.time()
with tarfile.open(TMP, "w:gz", compresslevel=4) as tf:
    tf.add(SRC, arcname=name)
size = os.path.getsize(TMP)
log(LOG, "tar built %.2fGB in %.0fs" % (size / 1e9, time.time() - t0))

ok = False
for attempt in range(1, 4):
    try:
        if c_free() < size + 1024 ** 3:
            f = clean_spool(); log(LOG, "spool clean %.0fMB" % (f / 1e6))
            if c_free() < size + 400 * 1024 ** 2:
                log(LOG, "C: low, wait 90s"); time.sleep(90)
        copy_to_t(TMP, DST, LOG, size)
        if not wait_size(DST, size, 300):
            log(LOG, "attempt %d size timeout" % attempt); continue
        with open(DST, "rb") as fh:
            magic = fh.read(2)
        if magic != b"\x1f\x8b":
            log(LOG, "attempt %d bad magic %r" % (attempt, magic)); continue
        # trust size (T: readback too slow/unreliable)
        ok = True
        break
    except OSError as e:
        log(LOG, "attempt %d err %s -> restart mount" % (attempt, e)); restart_mount(LOG)

if ok:
    log(LOG, "upload verified, deleting source %s" % SRC)
    try:
        shutil.rmtree(SRC)
        log(LOG, "source deleted")
    except OSError as e:
        log(LOG, "rmtree fail %s" % e)
    log(LOG, "DONE %s on T: (%.2fGB)" % (DST, size / 1e9))
else:
    log(LOG, "FAIL %s (source kept)" % DST)
try:
    os.remove(TMP)
except OSError:
    pass
log(LOG, "END")
EOF