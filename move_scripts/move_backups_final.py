import os, time, hashlib, shutil

SRC = "C:/Users/Ibm/OneDrive/Desktop/OKTIMAS_BACKUPS"
DST = "T:/OKTIMAS_BACKUPS"
LOG = "D:/_move_logs/backups_final.log"
L = open(LOG, "a", buffering=1)
L.write("=== START final backups move %s ===\n" % time.strftime("%Y-%m-%d %H:%M:%S"))

names = [f for f in os.listdir(SRC) if os.path.isfile(os.path.join(SRC, f))]
names.sort(key=lambda f: os.path.getsize(os.path.join(SRC, f)))

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            b = f.read(4 * 1024 * 1024)
            if not b: break
            h.update(b)
    return h.hexdigest()

for fn in names:
    sp = os.path.join(SRC, fn)
    tp = os.path.join(DST, fn)
    size = os.path.getsize(sp)
    h = sha(sp)
    L.write(f"START {fn} size={size} sha={h[:16]}\n")
    ok = False
    for attempt in range(1, 4):
        try:
            if os.path.exists(tp):
                try:
                    if os.path.getsize(tp) == size:
                        h2 = sha(tp)
                        L.write(f"  {fn} exists on T: size ok, sha check {h2[:16]} match={h2==h}\n")
                        if h2 == h:
                            ok = True
                            break
                except Exception as e2:
                    L.write(f"  {fn} existing check err: {e2}\n")
                try: os.remove(tp)
                except Exception: pass
            t0 = time.time()
            with open(sp, "rb") as fi:
                with open(tp, "wb") as fo:
                    shutil.copyfileobj(fi, fo, 4 * 1024 * 1024)
            L.write(f"  {fn} copied in {time.time()-t0:.0f}s; wait for upload...\n")
            got = False
            for i in range(90):
                time.sleep(5)
                try:
                    if os.path.getsize(tp) == size:
                        got = True
                        break
                except Exception:
                    pass
            if not got:
                L.write(f"  {fn} attempt {attempt}: size not visible after wait\n")
                continue
            t0 = time.time()
            h2 = sha(tp)
            L.write(f"  {fn} readback sha {h2[:16]} match={h2==h} in {time.time()-t0:.0f}s\n")
            if h2 == h:
                ok = True
                break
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
