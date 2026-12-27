# -*- coding: utf-8 -*-
"""Top space consumers inside the project (for freeing C: slack)."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def size(path, cap=3.0):
    total = 0
    skip = {".git", "node_modules"}
    for dirpath, dirnames, filenames in os.walk(path):
        if os.path.normcase(dirpath) != os.path.normcase(path):
            dirnames[:] = [d for d in dirnames if d not in skip]
        for fn in filenames:
            try:
                total += os.path.getsize(os.path.join(dirpath, fn))
            except OSError:
                pass
        if total > cap * 1024 ** 3:
            return total
    return total


rows = []
for name in os.listdir(ROOT):
    p = os.path.join(ROOT, name)
    if os.path.isdir(p):
        rows.append((size(p), name))
rows.sort(reverse=True)
for s, name in rows[:15]:
    print("%8.1f MB  %s" % (s / 1024 ** 2, name))
