import hashlib, time
L = open("D:/_move_logs/verify_partial.log", "w", buffering=1)
pairs = [
 ("C:/Users/Ibm/OneDrive/Desktop/OKTIMAS_BACKUPS/OKTIMAS_EMPIRE_20261024_210947.zip", "T:/OKTIMAS_BACKUPS/OKTIMAS_EMPIRE_20261024_210947.zip"),
 ("C:/Users/Ibm/OneDrive/Desktop/OKTIMAS_BACKUPS/OKTIMAS_EMPIRE_20261024_211958.zip", "T:/OKTIMAS_BACKUPS/OKTIMAS_EMPIRE_20261024_211958.zip"),
]
CH = 1024*1024
def head_tail_hash(p, n=CH):
    with open(p, "rb") as f:
        head = f.read(n)
        f.seek(-n, 2)
        tail = f.read(n)
        size = f.tell()
    return hashlib.sha256(head).hexdigest(), hashlib.sha256(tail).hexdigest(), size

for sp, tp in pairs:
    try:
        h1 = head_tail_hash(sp)
        L.write(f"SRC {sp.split('/')[-1]} size={h1[2]} head={h1[0][:12]} tail={h1[1][:12]}\n")
    except Exception as e:
        L.write(f"SRC ERR {sp}: {e}\n"); continue
    for tr in range(3):
        try:
            t0=time.time()
            h2 = head_tail_hash(tp)
            ok = h1[0]==h2[0] and h1[1]==h2[1] and h1[2]==h2[2]
            L.write(f"T: {tp.split('/')[-1]} try{tr+1} size={h2[2]} head={h2[0][:12]} tail={h2[1][:12]} MATCH={ok} dt={time.time()-t0:.1f}s\n")
            if ok: break
        except Exception as e:
            L.write(f"T: read try{tr+1} ERR {e}\n")
            time.sleep(3)
L.write("DONE\n"); L.close()
