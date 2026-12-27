import os, sys, shutil, stat, time
sys.argv = [sys.argv[0], sys.argv[1], "T:/x", "1"]
root = sys.argv[1]

def rmtree_force(p):
    bs = chr(92)
    pref = bs + bs + "?" + bs
    sp = str(p)
    if not sp.startswith(pref):
        p = pref + os.path.abspath(sp).replace("/", bs)

    def onexc(func, path, exc):
        try:
            os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
            func(path)
        except OSError:
            pass
    for _ in range(3):
        try:
            shutil.rmtree(p, onexc=onexc)
        except OSError:
            pass
        if not os.path.exists(p):
            return True
    return not os.path.exists(p)

t0 = time.time()
ok = bad = 0
for d in sorted(os.listdir(root)):
    p = os.path.join(root, d)
    if not os.path.isdir(p):
        continue
    if rmtree_force(p):
        ok += 1
    else:
        bad += 1
        print("FAILED", d, flush=True)
    if (ok + bad) % 25 == 0:
        print("progress ok=%d bad=%d %.0fs" % (ok, bad, time.time() - t0), flush=True)
print("done ok=%d bad=%d in %.0fs" % (ok, bad, time.time() - t0))
try:
    os.rmdir(root)
    print("root removed")
except OSError as e:
    print("root rmdir:", e)
    print("left:", os.listdir(root))
