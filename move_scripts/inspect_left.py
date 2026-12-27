import os, sys
root = sys.argv[1]
P = "\\\\?\\" + os.path.abspath(root)
tot = 0
n = 0
files = 0
sample = []
for d in os.listdir(P):
    p = os.path.join(P, d)
    if not os.path.isdir(p):
        continue
    n += 1
    for r, ds, fs in os.walk(p, onerror=lambda e: None):
        files += len(fs)
        for f in fs:
            try:
                tot += os.path.getsize(os.path.join(r, f))
            except OSError:
                pass
    if len(sample) < 3:
        ents = []
        for r, ds, fs in os.walk(p):
            ents.append((r[len(p):] or "/", len(ds), len(fs)))
            if len(ents) > 4:
                break
        sample.append((d, ents))
print("ROOT", root, "dirs", n, "files", files, "bytes", tot)
for s in sample:
    print(s)
