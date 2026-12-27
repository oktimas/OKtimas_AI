import os, time

base = "T:/OKTIMAS_FROM_CD/D"
names = sorted(os.listdir(base))[:8]
for n in names:
    p = os.path.join(base, n)
    sz = os.path.getsize(p)
    t0 = time.time()
    with open(p, "rb") as f:
        b = f.read(min(sz, 1024 * 1024))
    t1 = time.time()
    with open(p, "rb") as f:
        f.seek(max(sz - 1024 * 1024, 0))
        b2 = f.read(1024 * 1024)
    t2 = time.time()
    print("%-45s size=%9d head=%.2fs tail=%.2fs" % (n[:45], sz, t1 - t0, t2 - t1))
