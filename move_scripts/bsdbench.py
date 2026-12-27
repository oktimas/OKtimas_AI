import os, subprocess, sys, time
root = sys.argv[1]
out = "D:/_move_logs/okt_tar/bsdbench.tar"
repos = sorted(d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d)))
t0 = time.time()
p = subprocess.run([r"C:\Windows\System32\tar.exe", "-cf", out, "-C", root] + repos,
                   capture_output=True, text=True)
dt = time.time() - t0
res = "rc=%s err=%s size=%.2fGB in %.0fs" % (p.returncode, p.stderr[:300],
                                            os.path.getsize(out) / 1e9 if os.path.exists(out) else 0, dt)
open("D:/_move_logs/bsdbench.txt", "w").write("%s\n%s\n" % (root, res))
try:
    os.remove(out)
except OSError:
    pass
