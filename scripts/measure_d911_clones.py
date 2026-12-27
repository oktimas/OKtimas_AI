# -*- coding: utf-8 -*-
"""Measure clone sizes on D:/OKTIMAS_REPOS; mark which are integrated."""
import os
import json

D = r"D:\OKTIMAS_REPOS"
OUT = r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI\docs\repo_queue_parts\d911_clone_sizes_2026-12-07.txt"


def dirsize(path, cap=300 * 2**20):
    total = 0
    for root, dirs, files in os.walk(path):
        for f in files:
            try:
                total += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
        if total > cap:
            return total
    return total


def integrated_names():
    """Adapter/test/queue-based integrated repo keys (owner__name)."""
    names = set()
    # from queue JSON statuses
    q = r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI\docs\oktimas_repo_queue.json"
    data = json.load(open(q, encoding="utf-8"))
    for e in data:
        if str(e.get("status", "")).startswith("LICENSE_VERIFIED"):
            # key like 'owner/repo'
            key = (e.get("key") or "").lower()
            if "/" in key:
                names.add(key.replace("/", "__"))
    # from adapter filenames (repo684_*/repo814_*/repo911_*)
    B = r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI\brain"
    # adapters contain upstream URL in docstring; also clone_path
    for fn in os.listdir(B):
        if fn.startswith(("repo684_", "repo814_", "repo911_")):
            try:
                src = open(os.path.join(B, fn), encoding="utf-8", errors="replace").read()
            except Exception:
                continue
            if "github.com/" in src:
                import re
                for m in re.finditer(r"github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)", src):
                    names.add((m.group(1) + "__" + m.group(2)).lower())
    return names


def main():
    integrated = integrated_names()
    rows = []
    for d in os.listdir(D):
        p = os.path.join(D, d)
        if not os.path.isdir(p):
            continue
        rows.append((d, dirsize(p), d.lower() in integrated))
    rows.sort(key=lambda r: -r[1])
    total = sum(r[1] for r in rows)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("D: clone sizes (2026-12-07), total=%.2fGB, clones=%d, integrated=%d\n"
                % (total / 2**30, len(rows), sum(1 for r in rows if r[2])))
        for (name, size, integ) in rows:
            f.write("%10.1fMB  %s  %s\n" % (size / 2**20, "INTEGRATED" if integ else "keep       ", name))
    # summary of freeable space (integrated only)
    freeable = sum(r[1] for r in rows if r[2])
    print("clones=%d total=%.2fGB integrated=%.0fMB freeable" % (len(rows), total / 2**30, freeable / 2**20))
    print("top 25 (INTEGRATED only marked):")
    shown = 0
    for (name, size, integ) in rows:
        if shown < 25:
            print("  %8.0fMB %s %s" % (size / 2**20, "INTEG" if integ else "keep ", name))
            shown += 1


if __name__ == "__main__":
    main()
