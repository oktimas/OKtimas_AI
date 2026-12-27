# -*- coding: utf-8 -*-
"""Integrity check: every card claiming `present` must have a real clone on disk."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARDS = os.path.join(ROOT, "brain", "data", "repo_cards.json")

cards = json.load(open(CARDS, encoding="utf-8"))
claimed = {s: c for s, c in cards.items() if c.get("present")}
bad, empty, ok = [], [], 0
for slug, rec in claimed.items():
    path = rec.get("clone_path") or ""
    if not path or not os.path.isdir(path):
        bad.append((slug, path))
        continue
    files = 0
    for dirpath, dirnames, filenames in os.walk(path):
        dirnames[:] = [d for d in dirnames if d != ".git"]
        files += len(filenames)
        if files:
            break
    if files:
        ok += 1
    else:
        empty.append((slug, path))

print("cards claiming present :", len(claimed))
print("verified on disk       :", ok)
print("missing path           :", len(bad))
print("empty working tree     :", len(empty))
for slug, path in (bad + empty)[:15]:
    print("   ", slug, "->", path)
if "--repair" in sys.argv:
    import subprocess

    def checkout(path):
        gitdir = os.path.join(path, ".git")
        if not os.path.isdir(gitdir):
            return False
        try:
            p = subprocess.run(["git", "-C", path, "checkout", "-f", "HEAD"],
                               capture_output=True, text=True, timeout=60,
                               stdin=subprocess.DEVNULL)
            return p.returncode == 0
        except Exception:
            return False

    def has_files(path):
        for dirpath, dirnames, filenames in os.walk(path):
            dirnames[:] = [d for d in dirnames if d != ".git"]
            if filenames:
                return True
        return False

    from concurrent.futures import ThreadPoolExecutor, as_completed

    def fix_empty(item):
        slug, path = item
        if "--no-checkout" not in sys.argv and checkout(path) and has_files(path):
            return slug, "recovered"
        return slug, "absent"

    changed = recovered = 0
    results = {}
    with ThreadPoolExecutor(max_workers=8) as pool:
        futs = [pool.submit(fix_empty, it) for it in empty]
        for i, fut in enumerate(as_completed(futs, timeout=3600), 1):
            try:
                slug, verdict = fut.result()
            except Exception:
                continue
            results[slug] = verdict
            if i % 100 == 0:
                print("  checked %d/%d" % (i, len(empty)), flush=True)
    for slug, verdict in results.items():
        rec = cards[slug]
        if verdict == "recovered":
            rec.update({"present": True, "repair_note": "checkout from .git"})
            recovered += 1
        else:
            rec.update({"present": False,
                        "metadata_only": bool(rec.get("entry_points")),
                        "repair_note": "empty working tree, checkout failed"})
            changed += 1
    for slug, _path in bad:
        rec = cards[slug]
        rec.update({"present": False, "metadata_only": bool(rec.get("entry_points")),
                    "repair_note": "clone path missing"})
        changed += 1
    if changed or recovered:
        tmp = CARDS + ".fix.tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(cards, fh, ensure_ascii=False, indent=0, sort_keys=True)
        os.replace(tmp, CARDS)
    print("recovered by checkout:", recovered)
    print("marked absent        :", changed)
