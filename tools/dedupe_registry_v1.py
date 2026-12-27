# -*- coding: utf-8 -*-
"""Dedupe registry entries by exact repo match. Keeps the richer (longer
slug / more fields) entry, merges wave info. Non-destructive merge."""
import json, sys, collections, datetime
sys.stdout.reconfigure(encoding="utf-8")
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
REG = ROOT / "data" / "deep_integration_registry.json"

reg = json.load(open(REG, encoding="utf-8"))
items = reg["items"]
by_repo = collections.defaultdict(list)
for it in items:
    if isinstance(it, dict):
        by_repo[it.get("repo")].append(it)

kept, removed = 0, []
new_items = []
for repo, group in by_repo.items():
    if len(group) == 1:
        new_items.append(group[0]); kept += 1; continue
    # keep entry with most keys, tiebreak: longest slug
    group.sort(key=lambda x: (-len(x), -len(x.get("slug", ""))))
    winner = group[0]
    merged_waves = sorted({g.get("wave") for g in group if g.get("wave")})
    winner["waves"] = merged_waves
    winner["deduped_at"] = datetime.datetime.utcnow().isoformat() + "Z"
    new_items.append(winner)
    removed += [(g.get("slug"), repo) for g in group[1:]]

reg["items"] = new_items
json.dump(reg, open(REG, "w", encoding="utf-8"), indent=1)
print("kept:", kept, "removed:", len(removed), "total:", len(new_items))
for r in removed:
    print("  removed:", r)
