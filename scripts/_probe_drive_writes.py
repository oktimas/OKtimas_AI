import os, time, shutil

data = os.urandom(1024 * 1024)  # 1 MB
for letter in ["E", "P", "Q", "W", "Y", "Z", "S", "T", "G", "O", "R", "V", "X"]:
    root = letter + ":\\"
    if not os.path.exists(root):
        print(letter, "missing", flush=True)
        continue
    d = os.path.join(root, "_okt_probe")
    f = os.path.join(d, "probe.bin")
    t0 = time.time()
    try:
        os.makedirs(d, exist_ok=True)
        with open(f, "wb") as fh:
            fh.write(data)
            fh.flush()
        t1 = time.time()
        size = os.path.getsize(f)
        t2 = time.time()
        os.remove(f)
        try:
            os.rmdir(d)
        except OSError:
            pass
        print(f"{letter}: write={t1-t0:.1f}s size={size} stat={t2-t1:.2f}s", flush=True)
    except Exception as exc:
        print(f"{letter}: FAIL after {time.time()-t0:.1f}s {type(exc).__name__}: {exc}", flush=True)
