import os, time, hashlib, shutil

SRC = "C:/Users/Ibm/OneDrive/Desktop/OKTIMAS_BACKUPS"
DST = "T:/OKTIMAS_BACKUPS"
LOG = "D:/_move_logs/backups_v2.log"
L = open(LOG, "a", buffering=1)
L.write("=== START v2 %s ===\n" % time.strftime("%Y-%m-%d %H:%M:%S"))

names = [f for f in os.listdir(SRC) if os.path.isfile(os.path.join(SRC, f))]
names.sort(key=lambda f: os.path.getsize(os.path.join(SRC, f)))

def sha_local(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            b = f.read(4 * 1024 * 1024)
            if not b: break
            h.update(b)
    return h.hexdigest()

def sha_t(p, tries=4):
    for t in range(tries):
        try:
            return sha_local(p)
        except Exception as e:
            L.write(f"    sha_t try {t+1} err: {e}\n")
            time.sleep(3)
    return None

for fn in names:
    sp = os.path.join(SRC, fn)
    tp = os.path.join(DST, fn)
    size = os.path.getsize(sp)
    h = sha_local(sp)
    L.write(f"START {fn} size={size} sha={h[:16]}\n")
    ok = False

    # check if already on T: with right size + hash
    try:
        if os.path.exists(tp) and os.path.getsize(tp) == size:
            h2 = sha_t(tp)
            if h2 == h:
                L.write(f"  {fn}: already verified on T:\n")
                ok = True
            else:
                L.write(f"  {fn}: exists on T: but hash {h2} != {h[:16]}, will recopy\n")
    except Exception as e:
        L.write(f"  {fn}: existing check err: {e}\n")

    if not ok:
        for attempt in range(1, 4):
            try:
                try: os.remove(tp)
                except Exception: pass
                t0 = time.time()
                with open(sp, "rb") as fi, open(tp, "wb") as fo:
                    shutil.copyfileobj(fi, fo, 4 * 1024 * 1024)
                L.write(f"  {fn}: copy write returned {time.time()-t0:.0f}s; wait upload...\n")
                got = False
                for i in range(120):
                    time.sleep(5)
                    try:
                        if os.path.getsize(tp) == size:
                            got = True
                            break
                    except Exception:
                        pass
                if not got:
                    L.write(f"  {fn} attempt {attempt}: size never appeared\n")
                    continue
                h2 = sha_t(tp)
                if h2 == h:
                    L.write(f"  {fn} attempt {attempt}: hash MATCH\n")
                    ok = True
                    break
                L.write(f"  {fn} attempt {attempt}: hash mismatch {str(h2)[:16]}\n")
            except Exception as e:
                L.write(f"  {fn} attempt {attempt} ERR: {e}\n")
                time.sleep(5)

    if ok:
        try:
            os.remove(sp)
            L.write(f"DONE {fn}: verified, source deleted\n")
        except Exception as e:
            L.write(f"DONE {fn}: verified; source delete fail: {e}\n")
    else:
        L.write(f"FAIL {fn}: source kept\n")

L.write("=== ALL DONE %s ===\n" % time.strftime("%Y-%m-%d %H:%M:%S"))
L.close()
