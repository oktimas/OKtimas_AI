import os, time, hashlib
L = open("D:/_move_logs/test2.log", "w", buffering=1)
src = "C:/Users/Ibm/OneDrive/Desktop/OKTIMAS_BACKUPS/OKTIMAS_EMPIRE_20261024_210947.zip"
with open(src, "rb") as f:
    data = f.read(4*1024*1024)
h = hashlib.sha256(data).hexdigest()
for p in ("T:/_t2root.bin", "T:/OKTIMAS_BACKUPS/_t2.bin"):
    try:
        with open(p, "wb") as f:
            f.write(data)
        L.write(f"{p}: write ok\n")
    except Exception as e:
        L.write(f"{p}: write EXC {e}\n")
    time.sleep(3)
    try:
        with open(p, "rb") as f:
            rb = f.read()
        L.write(f"{p}: readback len={len(rb)} match={hashlib.sha256(rb).hexdigest()==h}\n")
        os.remove(p)
    except Exception as e:
        L.write(f"{p}: readback FAIL {e}\n")
L.write("DONE\n"); L.close()
