# -*- coding: utf-8 -*-
"""Read-only: biggest folders on C:, so we can pick 20 GB to move to USB."""
import os
import sys
import time

BASES = [
    r"C:\Users\Ibm\AppData\Local",
    r"C:\Users\Ibm\AppData\Roaming",
    r"C:\Users\Ibm",
    r"C:\Program Files",
    r"C:\Program Files (x86)",
    r"C:\Users\Ibm\OneDrive",
]


def tree_size(path):
    total = 0
    for root, _dirs, names in os.walk(path):
        for n in names:
            try:
                total += os.path.getsize(os.path.join(root, n))
            except OSError:
                pass
    return total


def main():
    skip = {"AppData", "OneDrive"}
    for base in BASES:
        if not os.path.isdir(base):
            print("MISSING %s" % base, flush=True)
            continue
        try:
            children = [d for d in os.listdir(base)
                        if os.path.isdir(os.path.join(base, d))]
        except OSError as exc:
            print("unreadable %s (%s)" % (base, exc), flush=True)
            continue
        rows = []
        for d in children:
            if base == r"C:\Users\Ibm" and d in skip:
                continue
            p = os.path.join(base, d)
            try:
                s = tree_size(p)
            except OSError:
                s = 0
            rows.append((s, d))
        rows.sort(reverse=True)
        print("\n### %s  (total %.2f GB)" % (base, sum(r[0] for r in rows) / 1073741824),
              flush=True)
        for s, d in rows[:15]:
            if s < 50 * 1048576:
                continue
            print("  %8.2f GB  %s" % (s / 1073741824, d), flush=True)
    print("\nDONE %s" % time.strftime("%H:%M:%S"), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
