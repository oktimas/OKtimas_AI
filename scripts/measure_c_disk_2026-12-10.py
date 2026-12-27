# -*- coding: utf-8 -*-
"""Read-only: where does C: space go (OKTIMAS side)?"""
import os
import sys

TARGETS = [
    r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI",
    r"C:\OKtimas",
    r"C:\OKTIMAS_REPOS",
]
SUB = ["_pylibs", "vendor", "models", "data", "brain", "docs", "repos",
       "_archive", "node_modules", ".git"]


def tree_size(path):
    total = 0
    files = 0
    for root, _dirs, names in os.walk(path):
        for n in names:
            try:
                total += os.path.getsize(os.path.join(root, n))
                files += 1
            except OSError:
                pass
    return total, files


def main():
    grand = 0
    for t in TARGETS:
        if not os.path.isdir(t):
            print("%-55s MISSING" % t)
            continue
        size, files = tree_size(t)
        grand += size
        print("%-55s %8.2f GB  (%d files)" % (t, size / 1073741824, files))
        if t == r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI":
            for name in SUB:
                p = os.path.join(t, name)
                if not os.path.isdir(p):
                    continue
                s, f = tree_size(p)
                print("    %-22s %8.2f GB  (%d files)" % (name, s / 1073741824, f))
    print("TOTAL OKTIMAS on C: %.2f GB" % (grand / 1073741824))
    return 0


if __name__ == "__main__":
    sys.exit(main())
