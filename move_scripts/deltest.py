import os, shutil, stat, sys, time

repo = sys.argv[1]
p = "\\\\?\\" + os.path.abspath(repo)
errs = []
def onexc(func, path, exc):
    try:
        os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
        func(path)
    except Exception as e:
        if len(errs) < 10:
            errs.append((path[-90:], type(e).__name__, str(e)[:120]))

t0 = time.time()
try:
    shutil.rmtree(p, onexc=onexc)
except Exception as e:
    print("TOP ERR", type(e).__name__, str(e)[:200])
print("exists after:", os.path.exists(p), "in %.1fs" % (time.time() - t0), "errs", len(errs))
for e in errs:
    print(e)
