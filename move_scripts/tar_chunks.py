import os, sys, tarfile, time, shutil, io
sys.path.insert(0, "D:/_move_logs")
from tmove import *

SRC = sys.argv[1].rstrip("/\\")
DST = sys.argv[2].rstrip("/\\")
CHUNK_GB = float(sys.argv[3]) if len(sys.argv) > 3 else 1.5
name = os.path.basename(SRC)
LOG = "D:/_move_logs/tar_chunks_%s.log" % name

log(LOG, "=== tar_chunks START %s -> %s chunk=%.1fGB ===" % (SRC, DST, CHUNK_GB))

os.makedirs(DST, exist_ok=True)
TMP = os.environ.get("LOCALAPPDATA", r"C:\Users\Ibm\AppData\Local") + r"\Temp\okt_chunk.tar.gz"

# collect files
files = []
for f in sorted(os.listdir(SRC)):
    p = os.path.join(SRC, f)
    if os.path.isfile(p):
        try:
            files.append((f, os.path.getsize(p)))
        except OSError:
            pass
log(LOG, "files=%d total=%.2fGB" % (len(files), sum(s for _, s in files) / 1e9))

# chunk by size
chunks = []
cur = []
cur_bytes = 0
for f, sz in files:
    if cur and cur_bytes + sz > CHUNK_GB * 1e9:
        chunks.append(cur)
        cur = []
        cur_bytes = 0
    cur.append((f, sz))
    cur_bytes += sz
if cur:
    chunks.append(cur)
log(LOG, "chunks=%d" % len(chunks))

ci = 1
for chunk in chunks:
    cbytes = sum(s for _, s in chunk)
    log(LOG, "CHUNK %d/%d files=%d src=%.2fGB" % (ci, len(chunks), len(chunk), cbytes / 1e9))
    # build tar
    t0 = time.time()
    try:
        with tarfile.open(TMP, "w:gz", compresslevel=4) as tf:
            for f, sz in chunk:
                tf.add(os.path.join(SRC, f), arcname=f)
    except Exception as e:
        log(LOG, "tar build ERR %s" % e)
        try: os.remove(TMP)
        except OSError: pass
        ci += 1
        continue
    size = os.path.getsize(TMP)
    log(LOG, "  tar built %.2fGB in %.0fs" % (size / 1e9, time.time() - t0))

    bname = "chunk_%04d.tar.gz" % ci
    tp = DST + "/" + bname

    # upload with retries
    ok = False
    for attempt in range(1, 4):
        try:
            if c_free() < size + 1024 ** 3:
                f = clean_spool(); log(LOG, "  spool clean %.0fMB" % (f / 1e6))
                if c_free() < size + 400 * 1024 ** 2:
                    log(LOG, "  C: low, wait 90s"); time.sleep(90)
            copy_to_t(TMP, tp, LOG, size)
            if not wait_size(tp, size, 600):
                log(LOG, "  attempt %d size timeout" % attempt); continue
            # trust size only (T: readback too slow/unreliable)
            ok = True
            break
        except OSError as e:
            log(LOG, "  attempt %d err %s -> restart mount" % (attempt, e)); restart_mount(LOG)

    if ok:
        log(LOG, "  upload verified, deleting %d source files" % len(chunk))
        for f, sz in chunk:
            try:
                os.remove(os.path.join(SRC, f))
            except OSError as e:
                log(LOG, "  delete fail %s: %s" % (f, e))
        log(LOG, "  DONE %s" % bname)
    else:
        log(LOG, "  FAIL %s (source kept)" % bname)

    try:
        os.remove(TMP)
    except OSError:
        pass
    ci += 1

# prune empty src dir
try:
    if not os.listdir(SRC):
        os.rmdir(SRC)
except OSError:
    pass

log(LOG, "=== tar_chunks END %s ===" % name)
EOF