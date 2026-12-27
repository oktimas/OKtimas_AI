import os, time, hashlib, json

SRC = "C:/Users/Ibm/OneDrive/Desktop/OKTIMAS_BACKUPS"
DST = "T:/OKTIMAS_BACKUPS"
CHUNK = 8 * 1024 * 1024
LOG = "D:/_move_logs/backups_chunks.log"
os.makedirs("D:/_move_logs", exist_ok=True)
L = open(LOG, "a", buffering=1)
L.write("=== START backups chunk move %s ===\n" % time.strftime("%Y-%m-%d %H:%M:%S"))

# small files first
names = [f for f in os.listdir(SRC) if os.path.isfile(os.path.join(SRC, f))]
names.sort(key=lambda f: os.path.getsize(os.path.join(SRC, f)))

for fn in names:
    sp = os.path.join(SRC, fn)
    size = os.path.getsize(sp)
    if size <= CHUNK:
        pp = os.path.join(DST, fn)
        ok = False
        for attempt in range(1, 4):
            try:
                with open(sp, "rb") as f:
                    data = f.read()
                h = hashlib.sha256(data).hexdigest()
                with open(pp, "wb") as f:
                    f.write(data)
                time.sleep(2.5)
                with open(pp, "rb") as f:
                    rb = f.read()
                if hashlib.sha256(rb).hexdigest() == h:
                    ok = True
                    break
            except Exception as e:
                L.write(f"ERR {fn} attempt {attempt}: {e}\n")
                time.sleep(2)
        if ok:
            os.remove(sp)
            L.write(f"DONE small {fn} ({size} bytes) verified, source deleted\n")
        else:
            L.write(f"FAIL small {fn} kept source\n")
        continue

    nchunks = (size + CHUNK - 1) // CHUNK
    manifest = {"file": fn, "size": size, "chunk_size": CHUNK, "chunks": []}
    ok_all = True
    L.write(f"START big {fn}: {size} bytes = {nchunks} chunks\n")
    with open(sp, "rb") as f:
        for i in range(nchunks):
            data = f.read(CHUNK)
            if not data:
                break
            h = hashlib.sha256(data).hexdigest()
            part = f"{fn}.part{i+1:03d}"
            pp = os.path.join(DST, part)
            written = False
            for attempt in range(1, 4):
                try:
                    with open(pp, "wb") as pf:
                        pf.write(data)
                    time.sleep(2.5)
                    with open(pp, "rb") as pf:
                        rb = pf.read()
                    if len(rb) == len(data) and hashlib.sha256(rb).hexdigest() == h:
                        written = True
                        break
                    L.write(f"  retry {part} attempt {attempt} size {len(rb)} vs {len(data)}\n")
                except Exception as e:
                    L.write(f"  ERR {part} attempt {attempt}: {e}\n")
                time.sleep(2)
            if not written:
                ok_all = False
                L.write(f"FAIL {part}: could not write+verify\n")
                break
            manifest["chunks"].append({"part": part, "bytes": len(data), "sha256": h})
            if (i + 1) % 5 == 0 or i == 0:
                L.write(f"  {fn} part {i+1}/{nchunks} OK\n")
    if ok_all:
        mpath = os.path.join(DST, fn + ".manifest.json")
        try:
            with open(mpath, "w") as mf:
                json.dump(manifest, mf)
            time.sleep(1)
        except Exception as e:
            L.write(f"  manifest write err: {e}\n")
        os.remove(sp)
        L.write(f"DONE big {fn}: {nchunks} chunks verified, source deleted\n")
    else:
        L.write(f"ABORT big {fn}: source kept\n")

L.write("=== ALL DONE %s ===\n" % time.strftime("%Y-%m-%d %H:%M:%S"))
L.close()
