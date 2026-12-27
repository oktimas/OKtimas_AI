import os, sys

def tree_info(root):
    bs = chr(92)
    p = bs + bs + "?" + bs + os.path.abspath(root).replace("/", bs)
    n = 0
    b = 0
    for r, ds, fs in os.walk(p, onerror=lambda e: None):
        n += len(fs)
        for f in fs:
            try:
                b += os.path.getsize(os.path.join(r, f))
            except OSError:
                pass
    return n, b

for line in open(sys.argv[1], encoding="utf-8"):
    root = line.strip()
    if not root:
        continue
    if not os.path.exists(root):
        print("MISSING", root)
        continue
    n, b = tree_info(root)
    print("%10.2f MB %7d files  %s" % (b / 1048576, n, root))
