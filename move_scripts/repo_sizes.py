import os, time, sys

OUT = "D:/_move_logs/repo_sizes.txt"
f = open(OUT, "w", buffering=1)
f.write("scan %s\n" % time.strftime("%H:%M:%S"))
for name in sorted(os.listdir("D:/")):
    if not name.startswith("OKTIMAS_REPOS"):
        continue
    root = "D:/" + name
    if not os.path.isdir(root):
        continue
    t0 = time.time()
    big = []
    tot = 0
    n = 0
    for d in sorted(os.listdir(root)):
        p = os.path.join(root, d)
        if not os.path.isdir(p):
            continue
        s = 0
        for r, ds, fs in os.walk(p):
            for x in fs:
                try:
                    s += os.path.getsize(os.path.join(r, x))
                except OSError:
                    pass
        tot += s
        n += 1
        if s > 4e8:
            big.append((d, s))
    f.write("%s repos=%d total=%.2fGB scan=%.0fs huge(>400MB)=%s\n" % (name, n, tot / 1e9, time.time() - t0,
            ", ".join("%s:%.2fGB" % (b[0], b[1] / 1e9) for b in sorted(big, key=lambda x: -x[1]))))
f.write("DONE %s\n" % time.strftime("%H:%M:%S"))
f.close()
