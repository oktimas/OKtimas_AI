# -*- coding: utf-8 -*-
"""Build the integration worklist: repos with no brain module, ordered.

Order: batch14 first (newest ask), then already-cloned (no download needed),
then everything else. Writes docs/repo_queue_parts/worklist_no_module.txt and a
batch14-only slice.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "brain", "data", "repo_verify_all.json")
OUT = os.path.join(ROOT, "docs", "repo_queue_parts", "worklist_no_module.txt")
OUT_B14 = os.path.join(ROOT, "docs", "repo_queue_parts", "worklist_batch14.txt")

rows = json.load(open(SRC, encoding="utf-8"))
gap = [r for r in rows if not r.get("module")]


def key(r):
    return (0 if "batch14" in r["sources"] else 1,
            0 if r["cloned"] else 1,
            r["slug"])


gap.sort(key=key)
b14 = [r for r in gap if "batch14" in r["sources"]]

for path, items, title in ((OUT, gap, "no-module worklist"),
                           (OUT_B14, b14, "batch14 no-module worklist")):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("# %s — %d repos (%s)\n" % (title, len(items), "2026-12-08"))
        for r in items:
            fh.write(r["slug"] + "\n")

print("no-module total=%d | batch14 slice=%d | already cloned in slice=%d"
      % (len(gap), len(b14), sum(1 for r in b14 if r["cloned"])))
print("wrote", OUT)
print("wrote", OUT_B14)
