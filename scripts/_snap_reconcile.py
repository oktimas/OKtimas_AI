"""Reconcile snapshot state vs what's actually on the drives (thread-timeout safe)."""
import glob
import json
import os
import threading
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
files = {}
for p in glob.glob(os.path.join(ROOT, "repo_sync", "state", "snapshots*.json")):
    try:
        d = json.load(open(p, encoding="utf-8"))
    except Exception:
        continue
    for k, v in d.get("repos", {}).items():
        if v.get("status") == "ok":
            files[k] = v
        else:
            files.setdefault(k, v)
ok = {k: v for k, v in files.items() if v.get("status") == "ok"}
print("ok entries:", len(ok))
bydrive = Counter(str(v.get("path", ""))[:2] for v in ok.values())
print("ok entries by drive letter:", dict(bydrive))


def check(path):
    res = {}
    th = threading.Thread(target=lambda: res.setdefault("e", os.path.exists(path)), daemon=True)
    th.start()
    th.join(8)
    return res.get("e")


exists = 0
missing = []
for k, v in ok.items():
    p = v.get("path", "")
    e = check(p)
    if e:
        exists += 1
    else:
        missing.append((k, p))
print("exist now:", exists, "missing:", len(missing))
print("missing sample:", missing[:10])
