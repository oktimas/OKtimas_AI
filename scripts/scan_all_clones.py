# -*- coding: utf-8 -*-
"""Scan every clone already on disk into a verified card (no network).

Why: several agent sessions cloned repos into the same roots; those clones are
evidence we can use immediately. This pass is fast and local, and it also picks
up clones made by scripts other than integrate_repo.py.

Usage: python scripts/scan_all_clones.py [--roots D:\OKTIMAS_REPOS;F:\OKTIMAS_REPOS]
"""
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import integrate_repo as ir  # noqa: E402

CARDS = os.path.join(ROOT, "brain", "data", "repo_cards.json")
LOCK = os.path.join(ROOT, "brain", "data", "repo_cards.lock")
LOG = os.path.join(ROOT, "_scan_all_clones.log")


def say(msg):
    line = "%s %s" % (time.strftime("%H:%M:%S"), msg)
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def main():
    roots = ir.CLONE_ROOTS
    if "--roots" in sys.argv:
        roots = [p for p in sys.argv[sys.argv.index("--roots") + 1].split(";") if p]
    cards = ir.load_cards()
    todo = []
    for root in roots:
        if not os.path.isdir(root):
            continue
        for name in os.listdir(root):
            path = os.path.join(root, name)
            if not os.path.isdir(path) or "__" not in name:
                continue
            owner, _, repo = name.partition("__")
            slug = ("%s/%s" % (owner, repo)).lower()
            rec = cards.get(slug)
            if rec and rec.get("present"):
                continue
            if not ir.clone_ready(path):
                continue
            todo.append((slug, path))
    todo.sort()
    say("scan-only pass: %d ready clones without a card (roots=%s)"
        % (len(todo), roots))
    if not todo:
        return 0
    with open(LOCK, "w", encoding="utf-8") as fh:
        fh.write(str(os.getpid()))
    try:
        from concurrent.futures import ThreadPoolExecutor

        def one(item):
            slug, path = item
            facts = {"slug": slug, "url": "https://github.com/" + slug,
                     "clone_path": path, "present": True,
                     "metadata_only": False,
                     "verified_at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
            try:
                facts.update(ir.scan(path))
            except Exception as exc:  # noqa: BLE001
                facts["error"] = str(exc)[:120]
            ir.merge_and_save({slug: facts})
            ir.update_queue(slug, "CLONED_VERIFIED_CARD", "scan-only pass")
            return slug

        with ThreadPoolExecutor(max_workers=6) as pool:
            for i, _ in enumerate(pool.map(one, todo), 1):
                if i % 50 == 0:
                    say("  %d/%d cards=%d" % (i, len(todo), len(ir.load_cards())))
        ir.flush_queue()
    finally:
        try:
            os.remove(LOCK)
        except OSError:
            pass
    say("done: cards now %d" % len(ir.load_cards()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
