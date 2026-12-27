# -*- coding: utf-8 -*-
"""Of the 77 already-cloned 911-list repos, which are already integrated (adapter exists)?"""
import os
import re

OUT_DIR = r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI\docs\repo_queue_parts"
D_CLONES = r"D:\OKTIMAS_REPOS"
BRAIN = r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI\brain"
TESTS = r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI\tests"

def slug(owner, name):
    return (owner + "__" + name).lower()

# collect adapter names mentioned in brain/*.py and tests/test_repo*
adapter_names = set()
for base in (BRAIN, TESTS):
    for fn in os.listdir(base):
        low = fn.lower()
        adapter_names.add(low)

cloned = set()
for d in os.listdir(D_CLONES):
    cloned.add(d.lower())

# load 911 summary to get the already_cloned list
txt = open(os.path.join(OUT_DIR, "batch_911_summary_2026-12-07.txt"), encoding="utf-8").read()
sec = txt.split("== ALREADY CLONED ON D: (")[1].split("==")[1]
rows = re.findall(r"(\d+)\. (.+?) -> (\S+)", sec)

not_done = []
done = []
for order, label, s in rows:
    short = s.split("__", 1)[1].lower()
    hit = any(short in a for a in adapter_names)
    if hit:
        done.append((order, label, s))
    else:
        not_done.append((order, label, s))

print("ALREADY-INTEGRATED (adapter/test file matches): %d" % len(done))
for o, l, s in done:
    print("  DONE  %s. %s (%s)" % (o, l, s))
print()
print("NOT-INTEGRATED YET: %d" % len(not_done))
for o, l, s in not_done:
    print("  TODO  %s. %s (%s)" % (o, l, s))
