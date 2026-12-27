"""T: (TeraBox) write probes: single big file, many small files, dir create."""
import os
import shutil
import time

root = r"T:\OKTIMAS_REPOS_210_SRC"
os.makedirs(root, exist_ok=True)
print("root ok:", os.path.isdir(root))

# 1) single 16 MB sequential file
t0 = time.time()
p = os.path.join(root, "_probe_16mb.bin")
try:
    with open(p, "wb") as f:
        for _ in range(16):
            f.write(b"0123456789abcdef" * (1024 * 1024 // 16))
        f.flush()
        os.fsync(f.fileno())
    dt = time.time() - t0
    size = os.path.getsize(p)
    print("single 16MB: %.2fs (%.1f MB/s) size=%d" % (dt, size / 1e6 / max(dt, 1e-6), size))
    t0 = time.time()
    os.remove(p)
    print("delete: %.2fs" % (time.time() - t0))
except Exception as exc:
    print("single file ERR:", type(exc).__name__, exc)

# 2) 30 small files
t0 = time.time()
d = os.path.join(root, "_probe_small")
try:
    os.makedirs(d, exist_ok=True)
    for i in range(30):
        with open(os.path.join(d, "f%02d.txt" % i), "w") as f:
            f.write("hello %d" % i)
    print("30 small files: %.2fs" % (time.time() - t0))
    t0 = time.time()
    shutil.rmtree(d, ignore_errors=True)
    print("rmtree: %.2fs" % (time.time() - t0))
except Exception as exc:
    print("small files ERR:", type(exc).__name__, exc)

# 3) tar.gz single file write test (an existing small archive from C temp)
print("done")
