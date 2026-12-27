import os, shutil, stat, time

def onerr(func, path, exc):
    try:
        os.chmod(path, stat.S_IWRITE)
        func(path)
    except Exception:
        pass

for p in [r'D:\OKTIMAS_REPOS_650M_SRC_FROMC', r'D:\OKTIMAS_REPOS_650GK_SRC_FROMC']:
    if os.path.exists(p):
        t0 = time.time()
        shutil.rmtree(p, onerror=onerr)
        print('deleted', p, round(time.time() - t0, 1), 's', flush=True)
    else:
        print('gone', p, flush=True)
print('ALL DONE', flush=True)
