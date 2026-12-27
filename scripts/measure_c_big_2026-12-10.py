# -*- coding: utf-8 -*-
"""Read-only: Windows leftovers and AppData size on C:."""
import os

TARGETS = [
    r"C:\Windows.old",
    r"C:\$Recycle.Bin",
    r"C:\Users\Ibm\AppData\Local",
    r"C:\Users\Ibm\AppData\Roaming",
    r"C:\Users\Ibm\OneDrive",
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
        print("%-42s MISSING" % t)
        continue
    try:
        s, f = tree_size(t)
    except OSError as exc:
        print("%-42s unreadable %s" % (t, exc))
        continue
    print("%-42s %8.2f GB (%d files)" % (t, s / 1073741824, f))
