# -*- coding: utf-8 -*-
"""Read-only: count clone folders on every OKTIMAS_REPOS store."""
import os

ROOTS = ["C:\\OKTIMAS_REPOS", "D:\\OKTIMAS_REPOS", "F:\\OKTIMAS_REPOS"]

for root in ROOTS:
    if not os.path.isdir(root):
        print("%-20s MISSING" % root)
        continue
    try:
        names = [d for d in os.listdir(root)
                 if os.path.isdir(os.path.join(root, d))]
    except OSError as exc:
        print("%-20s unreadable: %s" % (root, exc))
        continue
    git = sum(1 for d in names if os.path.isdir(os.path.join(root, d, ".git")))
    print("%-20s folders %-5d with .git %-5d no .git %d"
          % (root, len(names), git, len(names) - git))
