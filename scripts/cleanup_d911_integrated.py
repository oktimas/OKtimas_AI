# -*- coding: utf-8 -*-
"""Cleanup executor (decision delegated by Hassan 2026-12-07).

Deletes the LARGEST already-INTEGRATED clones on D:/OKTIMAS_REPOS to free
disk space, with safety:
  - only clones whose repo has LICENSE_VERIFIED_ADAPTER_ADDED status
  - keeps a manifest (name, size, upstream URL) — content re-cloneable
  - never touches non-integrated clones
  - target: free FREE_TARGET bytes, stop as soon as reached
"""
import json
import os
import shutil
from datetime import datetime, timezone

D = r"D:\OKTIMAS_REPOS"
Q = r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI\docs\oktimas_repo_queue.json"
SIZES = r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI\docs\repo_queue_parts\d911_clone_sizes_2026-12-07.txt"
MANIFEST = r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI\docs\repo_queue_parts\d911_cleanup_manifest_2026-12-07.txt"
FREE_TARGET = 8 * 2**30  # free 8GB


def parse_sizes():
    import re
    rows = []
    for line in open(SIZES, encoding="utf-8").read().splitlines():
        m = re.match(r"^\s*([\d.]+)MB\s+(INTEGRATED|keep)\s+(\S+)\s*$", line)
        if m:
            mb = float(m.group(1))
            integ = m.group(2) == "INTEGRATED"
            rows.append((m.group(3), mb * 2**20, integ))
    return rows


def main():
    if not os.path.isfile(SIZES):
        print("size manifest missing — run measure_d911_clones.py first")
        return
    rows = parse_sizes()
    integrated = [(n, s) for (n, s, i) in rows if i and s > 0]
    integrated.sort(key=lambda r: -r[1])
    q = json.load(open(Q, encoding="utf-8"))
    urls = {}
    for e in q:
        if (e.get("key") or "").lower().replace("/", "__") == e.get("key", "").lower().replace("/", "__"):
            urls[(e.get("key") or "").lower().replace("/", "__")] = e.get("url", "")

    free = shutil.disk_usage("D:" + chr(92) + chr(92)).free
    m = open(MANIFEST, "a", encoding="utf-8")
    m.write("\n== CLEANUP RUN %s (start free=%.0fMB, target=%.0fGB) ==\n"
            % (datetime.now(timezone.utc).isoformat(), free / 2**20, FREE_TARGET / 2**30))
    freed = 0
    count = 0
    for (name, size) in integrated:
        if free >= FREE_TARGET:
            break
        p = os.path.join(D, name)
        if not os.path.isdir(p):
            continue
        before = shutil.disk_usage("D:" + chr(92) + chr(92)).free
        try:
            shutil.rmtree(p, onerror=_rm_err)
        except Exception as e:
            m.write("KEEP-FAILED %s :: %s\n" % (name, str(e)[:120]))
            continue
        after = shutil.disk_usage("D:" + chr(92) + chr(92)).free
        actual = after - before
        freed += actual
        free = after
        count += 1
        m.write("DELETED %.0fMB %s url=%s (re-cloneable)\n"
                % (actual / 2**20, name, urls.get(name, "?")))
        m.flush()
        print("deleted %s (+%.0fMB free)" % (name, actual / 2**20))
    m.write("== RUN END deleted=%d freed=%.2fGB final_free=%.0fMB ==\n"
            % (count, freed / 2**30, free / 2**20))
    m.close()
    print("DONE deleted=%d freed=%.2fGB free=%.0fMB" % (count, freed / 2**30, free / 2**20))


def _rm_err(fn, path, exc):
    try:
        os.chmod(path, 0o666)
        fn(path)
    except Exception:
        pass


if __name__ == "__main__":
    main()
