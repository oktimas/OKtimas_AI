# -*- coding: utf-8 -*-
"""Measure what is eating D: — top dirs, biggest clones, reclaimable junk."""
import os
import sys

ROOT = r"D:\\"


def dir_size(path, cap=6.0):
    total = 0
    try:
        for dirpath, dirnames, filenames in os.walk(path):
            for fn in filenames:
                try:
                    total += os.path.getsize(os.path.join(dirpath, fn))
                except OSError:
                    pass
            if total > cap * 1024 ** 3:
                return total
    except Exception:
        pass
    return total


def main():
    tops = []
    for name in os.listdir(ROOT):
        path = os.path.join(ROOT, name)
        if os.path.isdir(path):
            tops.append((dir_size(path), path))
    tops.sort(reverse=True)
    print("== D: top-level directories")
    for size, path in tops[:15]:
        print("  %8.2f GB  %s" % (size / 1024 ** 3, path))

    repos = os.path.join(ROOT, "OKTIMAS_REPOS")
    if os.path.isdir(repos):
        clones = []
        for name in os.listdir(repos):
            path = os.path.join(repos, name)
            if os.path.isdir(path):
                clones.append((dir_size(path), name))
        clones.sort(reverse=True)
        print("\n== biggest clones (top 25 of %d)" % len(clones))
        for size, name in clones[:25]:
            print("  %8.2f GB  %s" % (size / 1024 ** 3, name))
        total = sum(s for s, _ in clones)
        print("\nclones total: %.2f GB" % (total / 1024 ** 3))
        # reclaimable junk inside clones
        junk = {"node_modules": 0, "vendor": 0, ".git": 0, "dist": 0, "build": 0}
        for name in os.listdir(repos):
            base = os.path.join(repos, name)
            if not os.path.isdir(base):
                continue
            for sub in junk:
                p = os.path.join(base, sub)
                if os.path.isdir(p):
                    junk[sub] += dir_size(p, cap=2.0)
        print("\n== reclaimable-looking dirs inside clones")
        for k, v in junk.items():
            print("  %8.2f GB  %s" % (v / 1024 ** 3, k))


if __name__ == "__main__":
    main()
