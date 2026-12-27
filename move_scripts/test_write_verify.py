import os, time, hashlib
L = open("D:/_move_logs/test_write_verify.log", "w", buffering=1)
src = "C:/Users/Ibm/OneDrive/Desktop/OKTIMAS_BACKUPS/OKTIMAS_EMPIRE_20261024_210947.zip"
with open(src, "rb") as f:
    data = f.read(4*1024*1024)
h = hashlib.sha256(data).hexdigest()
L.write(f"src chunk 4MB sha={h[:16]}\n")
p = "T:/OKTIMAS_BACKUPS/_vwtest.bin"
try:
    with open(p, "wb") as f:
        f.write(data)
    L.write("write call returned normally\n")
except Exception as e:
    L.write(f"write exception (will still check): {e}\n")
for wait in (2, 5, 10, 20):
    time.sleep(wait)
    try:
        with open(p, "rb") as f:
            rb = f.read()
        ok = hashlib.sha256(rb).hexdigest() == h and len(rb) == len(data)
        L.write(f"after +{wait}s readback len={len(rb)} match={ok}\n")
        if ok:
            break
    except Exception as e:
        L.write(f"after +{wait}s read FAIL: {e}\n")
try:
    os.remove(p)
    L.write("removed test file\n")
except Exception as e:
    L.write(f"remove fail: {e}\n")
L.write("DONE\n"); L.close()
