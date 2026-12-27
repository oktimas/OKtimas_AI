import os, sys, time
sys.path.insert(0, "D:/_move_logs")
from tmove import *

SRC = sys.argv[1].rstrip("/\\")
DST = sys.argv[2].rstrip("/\\")
LOG = "D:/_move_logs/move_flat_%s.log" % os.path.basename(SRC)

log(LOG, "=== move_flat START %s -> %s ===" % (SRC, DST))
os.makedirs(DST, exist_ok=True)

files = sorted(f for f in os.listdir(SRC) if os.path.isfile(os.path.join(SRC, f)))
log(LOG, "files=%d total=%.2fGB" % (len(files), sum(os.path.getsize(os.path.join(SRC,f)) for f in files)/1e9))

done = 0; failed = 0
for i, f in enumerate(files, 1):
    sp = os.path.join(SRC, f)
    tp = os.path.join(DST, f)
    try:
        sz = os.path.getsize(sp)
    except OSError as e:
        log(LOG, "stat fail %s: %s" % (f, e)); failed += 1; continue
    # already on T with same size -> trust
    try:
        if os.path.exists(tp) and os.path.getsize(tp) == sz:
            log(LOG, "%d/%d SKIP (exists) %s" % (i, len(files), f))
            try:
                os.remove(sp)
            except OSError as e:
                log(LOG, "  delete fail %s: %s" % (f, e))
            done += 1
            continue
    except OSError:
        pass
    # remove partial/broken dst
    try:
        if os.path.exists(tp):
            os.remove(tp)
    except OSError:
        pass

    ok = False
    for attempt in range(1, 4):
        try:
            if c_free() < sz + 1024**3:
                freed = clean_spool(120)
                log(LOG, "  spool clean %.0fMB Cfree=%.2fGB" % (freed/1e6, c_free()/1e9))
                if c_free() < sz + 400*1024**2:
                    log(LOG, "  C low, wait 90s"); time.sleep(90)
            copy_to_t(sp, tp, LOG, sz)
            if not wait_size(tp, sz, 360):
                log(LOG, "  attempt %d size timeout -> restart mount" % attempt)
                try: os.remove(tp)
                except OSError: pass
                time.sleep(120)
                restart_mount(LOG, wait=90)
                continue
            ok = True
            break
        except OSError as e:
            log(LOG, "  attempt %d err %s -> restart mount" % (attempt, e))
            time.sleep(120)
            restart_mount(LOG, wait=90)
    if ok:
        try:
            os.remove(sp)
        except OSError as e:
            log(LOG, "  delete fail %s: %s" % (f, e))
        done += 1
        if i % 10 == 0 or i == len(files):
            log(LOG, "progress %d/%d done=%d failed=%d" % (i, len(files), done, failed))
    else:
        failed += 1
        log(LOG, "FAIL %s" % f)

log(LOG, "=== move_flat END done=%d failed=%d remaining=%d ===" % (done, failed, len(os.listdir(SRC)) if os.path.isdir(SRC) else 0))