# -*- coding: utf-8 -*-
"""Worklist: repos already cloned on disk but without a verified card yet."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERIFY = os.path.join(ROOT, "brain", "data", "repo_verify_all.json")
CARDS = os.path.join(ROOT, "brain", "data", "repo_cards.json")
OUT = os.path.join(ROOT, "docs", "repo_queue_parts", "worklist_cloned_uncarded.txt")

rows = json.load(open(VERIFY, encoding="utf-8"))
try:
    cards = json.load(open(CARDS, encoding="utf-8"))
except Exception:
    cards = {}

todo = [r["slug"] for r in rows if r.get("cloned") and r["slug"] not in cards]
todo.sort()
with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
    fh.write("# cloned but uncarded — %d repos (2026-12-08)\n" % len(todo))
    for slug in todo:
        fh.write(slug + "\n")
print("cloned-and-uncarded=%d | cards=%d" % (len(todo), len(cards)))
print("wrote", OUT)
