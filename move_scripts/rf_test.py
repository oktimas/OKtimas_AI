import os, sys, shutil, stat, time
src = open("D:/_move_logs/tar_batch.py", encoding="utf-8").read().splitlines()
start = next(i for i, l in enumerate(src) if l.startswith("def rmtree_force"))
end = next(i for i, l in enumerate(src) if l.startswith("def load_state"))
ns = {"os": os, "shutil": shutil, "stat": stat}
exec("\n".join(src[start:end]), ns)
target = sys.argv[1]
t0 = time.time()
print("before exists", os.path.exists("\\\\?\\" + os.path.abspath(target)))
try:
    ns["rmtree_force"](target)
except Exception as e:
    print("RAISED", type(e).__name__, str(e)[:200])
print("after exists", os.path.exists("\\\\?\\" + os.path.abspath(target)), "%.1fs" % (time.time() - t0))
print("prefix value:", repr(ns["rmtree_force"].__code__.co_consts[:8]))
