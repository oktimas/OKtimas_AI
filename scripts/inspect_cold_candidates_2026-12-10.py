# -*- coding: utf-8 -*-
"""Read-only: composition of the cold-data candidates for the USB move."""
import os
import sys

TARGETS = [
    r"C:\Users\Ibm\AppData\Local\hermes",
    r"C:\Users\Ibm\AppData\Roaming\Xiaomi MiMo AI",
    r"C:\Users\Ibm\AppData\Local\GitHubDesktop",
    r"C:\Users\Ibm\.qoder",
    r"C:\Users\Ibm\.copilot",
    r"C:\Users\Ibm\.codex",
    r"C:\Users\Ibm\.trae",
    r"C:\Users\Ibm\.gemini",
    r"C:\Users\Ibm\.mimocode",
    r"C:\Users\Ibm\.local",
    r"C:\Users\Ibm\AppData\Local\StreamingVideoProvider",
    r"C:\Users\Ibm\AppData\Local\Packages",
    r"C:\Users\Ibm\AppData\Roaming\npm",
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
    grand = 0.0
    for base in TARGETS:
        if not os.path.isdir(base):
            print("MISSING %s" % base, flush=True)
            continue
        rows = []
        try:
            entries = sorted(os.listdir(base))
        except OSError as exc:
            print("unreadable %s (%s)" % (base, exc), flush=True)
            continue
        for d in entries:
            p = os.path.join(base, d)
            if not os.path.isdir(p):
                continue
            rows.append((size_of(p), d))
        rows.sort(reverse=True)
        total = sum(r[0] for r in rows)
        grand += total
        print("\n### %s  (%.2f GB)" % (base, total / GB), flush=True)
        for s, d in rows[:6]:
            print("  %7.2f GB  %s" % (s / GB, d), flush=True)
    print("\nGRAND %.2f GB" % (grand / GB), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
