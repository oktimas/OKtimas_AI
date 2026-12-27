# -*- coding: utf-8 -*-
"""Read-only: what is inside the hot folders, and how fast is the USB drive."""
import os
import sys
import time

TARGETS = [
    r"C:\Users\Ibm\.zcode",
    r"C:\Users\Ibm\.vscode",
    r"C:\Users\Ibm\AppData\Roaming\npm",
    r"C:\Users\Ibm\AppData\Local\Google",
]
GB = 1073741824.0


def size_of(path):
    total = 0
    for root, _d, names in os.walk(path):
        for n in names:
            try:
                total += os.path.getsize(os.path.join(root, n))
            except OSError:
                pass
    return total


def main():
    for base in TARGETS:
        if not os.path.isdir(base):
            print("MISSING %s" % base, flush=True)
            continue
        rows = []
        for d in sorted(os.listdir(base)):
            p = os.path.join(base, d)
            if not os.path.isdir(p):
                continue
            rows.append((size_of(p), d))
        rows.sort(reverse=True)
        print("\n### %s  (%.2f GB)" % (base, sum(r[0] for r in rows) / GB), flush=True)
        for s, d in rows[:8]:
            print("  %7.2f GB  %s" % (s / GB, d), flush=True)
    print("\nDONE", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
