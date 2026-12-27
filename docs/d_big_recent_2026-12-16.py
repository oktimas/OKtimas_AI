import os, time, sys
from concurrent.futures import ThreadPoolExecutor

ROOT = "D:\\\\"[:-2] + "\\" if False else "D:\\"
CUT = time.time() - 4 * 3600
MIN = 50 * 1024 * 1024


def scan(top):
    hits = []
    total = 0
    for root, dirs, files in os.walk(top, onerror=lambda e: None):
        for f in files:
            p = os.path.join(root, f)
            try:
                st = os.stat(p, follow_symlinks=False)
            except OSError:
                continue
            total += st.st_size
            if st.st_size >= MIN and st.st_mtime >= CUT:
                hits.append((st.st_size, st.st_mtime, p))
    return top, total, hits


tops = [os.path.join(ROOT, d) for d in os.listdir(ROOT) if os.path.isdir(os.path.join(ROOT, d)) and d != "$RECYCLE.BIN"]
with ThreadPoolExecutor(max_workers=8) as ex:
    for top, total, hits in ex.map(scan, tops):
        print(f"{total/1048576:10.1f} MB  {top}", flush=True)
        for s, m, p in sorted(hits, reverse=True)[:10]:
            print(f"      {s/1048576:9.1f} MB  {time.strftime('%m-%d %H:%M', time.localtime(m))}  {p}", flush=True)
print("DONE")
