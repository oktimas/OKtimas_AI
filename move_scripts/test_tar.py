import os, tarfile, time, io

D = "D:/OKTIMAS_REPOS"
repos = sorted(os.listdir(D))
print("repos:", len(repos))

# path length + symlink + total sample
maxlen = 0
sym = 0
nfiles = 0
nbytes = 0
t0 = time.time()
for rp in repos[:40]:
    p = os.path.join(D, rp)
    for r, ds, fs in os.walk(p):
        nfiles += len(fs)
        for f in fs:
            fp = os.path.join(r, f)
            maxlen = max(maxlen, len(fp))
            try:
                nbytes += os.path.getsize(fp)
            except OSError:
                pass
        for dd in ds:
            dp = os.path.join(r, dd)
            try:
                if os.path.islink(dp):
                    sym += 1
            except OSError:
                pass
print("first40 repos: files=%d bytes=%.2fGB maxpath=%d symlinks=%d scan=%.1fs" % (nfiles, nbytes / 1e9, maxlen, sym, time.time() - t0))

# tar one repo
rp = repos[3]
p = os.path.join(D, rp)
out = "C:/Users/Ibm/AppData/Local/Temp/okt_tartest.tar.gz"
t0 = time.time()
with tarfile.open(out, "w:gz", compresslevel=1) as tf:
    tf.add(p, arcname=rp)
dt = time.time() - t0
print("tar %s: src=%.1fMB -> gz=%.1fMB in %.1fs" % (rp, sum(os.path.getsize(os.path.join(r, f)) for r, ds, fs in os.walk(p) for f in fs) / 1e6, os.path.getsize(out) / 1e6, dt))
os.remove(out)
