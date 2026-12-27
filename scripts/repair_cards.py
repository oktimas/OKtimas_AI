# -*- coding: utf-8 -*-
"""One-off repair: mark cards as absent when their clone path no longer exists."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARDS = os.path.join(ROOT, "brain", "data", "repo_cards.json")

with open(CARDS, encoding="utf-8") as fh:
    cards = json.load(fh)
fixed = []
for slug, rec in cards.items():
    if rec.get("present") and not os.path.isdir(rec.get("clone_path") or ""):
        rec.update({"present": False, "files": 0, "size_mb": 0, "languages": [],
                    "entry_points": [], "test_dirs": [], "readme_bytes": 0,
                    "head_commit": "",
                    "license": {"spdx": "unknown", "file": ""},
                    "metadata_only": False,
                    "repair_note": "clone path vanished; marked absent"})
        fixed.append(slug)
if fixed:
    tmp = CARDS + ".repair.tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(cards, fh, ensure_ascii=False, indent=0, sort_keys=True)
    os.replace(tmp, CARDS)
print("repaired:", fixed[:20], "count", len(fixed))
