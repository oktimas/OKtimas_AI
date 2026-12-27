import os, time, sys
root = "\\\\?\\D:\\OKTIMAS_REPOS_650D_SRC"
t0 = time.time()
files = 0
dirs = 0
try:
    for dp, ds, fs in os.walk(root):
        dirs += 1
        files += len(fs)
        if time.time() - t0 > 120:
            print("TIMEOUT at", files, "files", dirs, "dirs"); sys.exit(0)
    print("WALK OK: %d files, %d dirs in %.0fs" % (files, dirs, time.time()-t0))
except Exception as e:
    import traceback; traceback.print_exc()
    print("WALK CRASH:", repr(e))