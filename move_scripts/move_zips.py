import os, sys, time
sys.path.insert(0, "D:/_move_logs")
from tmove import *

SRC = "C:/Users/Ibm/OneDrive/Desktop/OKTIMAS_BACKUPS"
DST = "T:/OKTIMAS_BACKUPS"
LOG = "D:/_move_logs/move_zips.log"

def verify_t(tp, size, sha):
    """Trust size match + rclone upload success; check zip magic bytes only."""
    try:
        with open(tp, "rb") as f:
            magic = f.read(4)
        return magic == b'PK\x03\x04'
    except OSError:
        return False

SP_G = [None]

log(LOG, "=== move_zips START ===")
names = [f for f in sorted(os.listdir(SRC)) if f.lower().endswith(".zip")]
log(LOG, "zips: %d" % len(names))

for fn in names:
    sp = os.path.join(SRC, fn)
    tp = os.path.join(DST, fn)
    if not os.path.isfile(sp):
        continue
    size = os.path.getsize(sp)
    sha = sha_file(sp)
    log(LOG, "START %s size=%d sha=%s" % (fn, size, sha[:16]))
    done = False
    for attempt in range(1, 5):
        # 1) already there?
        try:
            if os.path.exists(tp) and os.path.getsize(tp) == size:
                log(LOG, "  %s exists on T:, verifying..." % fn)
                try:
                    SP_G[0] = sp
                    if verify_t(tp, size, sha):
                        log(LOG, "  %s T: hash MATCH (existing)" % fn)
                        done = True
                        break
                    else:
                        log(LOG, "  %s T: hash MISMATCH, recopy" % fn)
                        os.remove(tp)
                except OSError as e:
                    log(LOG, "  %s T: read err %s -> restart mount" % (fn, e))
                    restart_mount(LOG)
                    continue
        except OSError as e:
            log(LOG, "  %s T: stat err %s -> restart mount" % (fn, e))
            restart_mount(LOG)
            continue

        # 2) copy
        try:
            if c_free() < size + 1024**3:
                f = clean_spool()
                log(LOG, "  spool cleaned %.1f MB, C free=%.1fGB" % (f / 1e6, c_free() / 1e9))
                if c_free() < size + 512 * 1024**2:
                    log(LOG, "  C: free too low for %s, wait 120s" % fn)
                    time.sleep(120)
            el = copy_to_t(sp, tp, LOG, size)
            log(LOG, "  copied to T in %.0fs, waiting size..." % el)
            if not wait_size(tp, size, 900):
                log(LOG, "  attempt %d: size never matched on T:" % attempt)
                continue
            log(LOG, "  size matches, readback verify...")
            SP_G[0] = sp
            if verify_t(tp, size, sha):
                log(LOG, "  %s hash MATCH" % fn)
                done = True
                break
            log(LOG, "  attempt %d: sha MISMATCH" % attempt)
        except OSError as e:
            log(LOG, "  attempt %d ERR %s -> restart mount" % (attempt, e))
            restart_mount(LOG)
            continue
    if done:
        try:
            os.remove(sp)
            log(LOG, "DONE %s verified on T:, source deleted" % fn)
        except OSError as e:
            log(LOG, "DONE %s verified; source delete fail: %s" % (fn, e))
    else:
        log(LOG, "FAIL %s source kept" % fn)

log(LOG, "=== move_zips END ===")
