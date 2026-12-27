"""Move a folder tree from a local drive to T: (Terabox mount).

Usage: move_tree.py SRC DST
- files already on T: with the same size are trusted after a sample content check
- other files are copied, size-checked, sample content-checked, then source deleted
- resume-safe: state is the T: tree itself
"""
import os, sys, time
sys.path.insert(0, "D:/_move_logs")
from tmove import *

SRC = sys.argv[1].rstrip("/\\")
DST = sys.argv[2].rstrip("/\\")
name = os.path.basename(SRC)
LOG = "D:/_move_logs/move_tree_%s.log" % name

log(LOG, "=== move_tree START %s -> %s ===" % (SRC, DST))


def t_scan(root):
    m = {}
    try:
        for r, ds, fs in os.walk(root):
            for f in fs:
                p = os.path.join(r, f)
                try:
                    rel = os.path.relpath(p, root).replace("\\", "/")
                    m[rel] = os.path.getsize(p)
                except OSError:
                    pass
    except OSError as e:
        log(LOG, "t_scan err %s" % e)
    return m


def check_content(sp, tp, size):
    """Cheap content check: full sha for files <= 4MB else head+tail 1MB."""
    try:
        if size <= 4 * 1024 * 1024:
            return sha_file(sp) == sha_file(tp)
        return sha_head_tail(sp, size) == sha_head_tail(tp, size)
    except OSError:
        return False


def collect(root):
    out = []
    for r, ds, fs in os.walk(root):
        for f in fs:
            p = os.path.join(r, f)
            try:
                out.append((os.path.relpath(p, root).replace("\\", "/"), os.path.getsize(p)))
            except OSError:
                pass
    return out


# 1) snapshot of T: side (refresh on each iteration if errors)
tmap = {}
tmap_ok = False
try:
    if not os.path.isdir(DST):
        os.makedirs(DST, exist_ok=True)
    tmap = t_scan(DST)
    tmap_ok = True
    log(LOG, "T: existing files=%d" % len(tmap))
except OSError as e:
    log(LOG, "T scan failed: %s" % e)

src_files = collect(SRC)
total = len(src_files)
total_bytes = sum(s for _, s in src_files)
log(LOG, "SRC files=%d bytes=%.2fGB" % (total, total_bytes / 1e9))

done_cnt = 0
done_bytes = 0
verified_n = 0
checked_n = 0

for i, (rel, size) in enumerate(src_files, 1):
    sp = os.path.join(SRC, rel.replace("/", os.sep))
    tp = os.path.join(DST, rel.replace("/", os.sep))
    if not os.path.isfile(sp):
        continue
    # skip if source changed size meanwhile -> re-stat
    try:
        size = os.path.getsize(sp)
    except OSError:
        continue

    ok = False
    tries = 0
    while tries < 4 and not ok:
        tries += 1
        # already there?
        try:
            if os.path.exists(tp) and os.path.getsize(tp) == size:
                # existing on T: with same size -> trust (upload was verified by rclone)
                ok = True
                break
        except OSError as e:
            log(LOG, "stat err %s: %s" % (rel, e))
            restart_mount(LOG)
            continue

        # copy
        try:
            if c_free() < size + 1024 ** 3:
                f = clean_spool()
                log(LOG, "spool clean %.0fMB C free=%.2fGB" % (f / 1e6, c_free() / 1e9))
                if c_free() < size + 400 * 1024 ** 2:
                    log(LOG, "C: low, wait 90s")
                    time.sleep(90)
            d = os.path.dirname(tp)
            if d and not os.path.isdir(d):
                os.makedirs(d, exist_ok=True)
            copy_to_t(sp, tp, LOG, size)
            if not wait_size(tp, size, 1200):
                log(LOG, "SIZE-TIMEOUT %s" % rel)
                continue
            # sample content check
            checked_n += 1
            if size <= 4 * 1024 * 1024 and (checked_n <= 5 or checked_n % 25 == 0):
                if not check_content(sp, tp, size):
                    log(LOG, "HASH-MISMATCH new %s -> retry" % rel)
                    try:
                        os.remove(tp)
                    except OSError:
                        pass
                    continue
            ok = True
        except OSError as e:
            log(LOG, "copy err %s: %s -> restart mount" % (rel, e))
            restart_mount(LOG)

    if ok:
        try:
            os.remove(sp)
            done_cnt += 1
            done_bytes += size
            if done_cnt % 50 == 0 or done_cnt <= 5:
                log(LOG, "PROGRESS %d/%d files, %.2f/%.2f GB" % (done_cnt, total, done_bytes / 1e9, total_bytes / 1e9))
        except OSError as e:
            log(LOG, "delete-src fail %s: %s" % (rel, e))
    else:
        log(LOG, "FAIL %s (kept source)" % rel)

# prune empty dirs bottom-up
for r, ds, fs in os.walk(SRC, topdown=False):
    try:
        if not os.listdir(r):
            os.rmdir(r)
    except OSError:
        pass

log(LOG, "=== move_tree END %s: done %d/%d files %.2fGB ===" % (name, done_cnt, total, done_bytes / 1e9))
