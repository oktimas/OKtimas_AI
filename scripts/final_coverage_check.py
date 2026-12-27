# -*- coding: utf-8 -*-
"""Final coverage check: does EVERY repo in the union have a verified card?"""
import json
import os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERIFY = os.path.join(ROOT, "brain", "data", "repo_verify_all.json")
CARDS = os.path.join(ROOT, "brain", "data", "repo_cards.json")

verify = json.load(open(VERIFY, encoding="utf-8"))
cards = json.load(open(CARDS, encoding="utf-8"))
slugs = [r["slug"] for r in verify]
missing = [s for s in slugs if s not in cards]

kinds = Counter()
for s in slugs:
    c = cards.get(s) or {}
    if c.get("present"):
        kinds["cloned+verified"] += 1
    elif c.get("unavailable"):
        kinds["unavailable(404/moved)"] += 1
    elif c.get("metadata_only"):
        kinds["metadata-verified"] += 1
    elif c:
        kinds["card-only"] += 1
    else:
        kinds["MISSING"] += 1

print("union repos      :", len(slugs))
print("cards total      :", len(cards))
for k, v in kinds.most_common():
    print("  %-24s %d" % (k, v))
print("missing slugs    :", len(missing))
for s in missing[:20]:
    print("   ", s)
