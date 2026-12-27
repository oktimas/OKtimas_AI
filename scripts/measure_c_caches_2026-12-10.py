# -*- coding: utf-8 -*-
"""Read-only: sizes of C: cache/temp folders that are safe to clear."""
import os

TARGETS = [
    r"C:\Users\Ibm\AppData\Local\pip\cache",
    r"C:\Users\Ibm\AppData\Local\npm-cache",
    r"C:\Users\Ibm\AppData\Local\Temp",
    r"C:\Users\Ibm\AppData\Local\uv",
    r"C:\Users\Ibm\AppData\Local\Microsoft\Windows\INetCache",
    r"C:\Windows\SoftwareDistribution\Download",
    r"C:\Python315",
]


def tree_size(path):
    total, files = 0, 0
    for root, _dirs, names in os.walk(path):
        for n in names:
            try:
                total += os.path.getsize(os.path.join(root, n))
                files += 1
            except OSError:
                pass
    return total, files


for t in TARGETS:
    if not os.path.isdir(t):
        print("%-60s MISSING" % t)
        continue
    try:
        s, f = tree_size(t)
    except OSError as exc:
        print("%-60s unreadable %s" % (t, exc))
        continue
    print("%-60s %8.2f GB (%d files)" % (t, s / 1073741824, f))
