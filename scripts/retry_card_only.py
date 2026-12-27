# -*- coding: utf-8 -*-
"""Retry cards that have neither a clone nor verified metadata ("card-only")."""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import integrate_repo as ir  # noqa: E402

CARDS = os.path.join(ROOT, "brain", "data", "repo_cards.json")


def main():
    cards = ir.load_cards()
    todo = []
    for slug, rec in cards.items():
        if rec.get("present") or rec.get("unavailable"):
            continue
        if rec.get("metadata_only"):
            continue
        if (rec.get("license") or {}).get("file") or rec.get("entry_points"):
            continue
        todo.append(slug)
    print("card-only slugs to retry:", len(todo), flush=True)
    if not todo:
        return 0
    with ThreadPoolExecutor(max_workers=12) as pool:
        for i, _ in enumerate(pool.map(lambda s: ir.integrate(s, False, True), todo), 1):
            if i % 50 == 0:
                print("  %d/%d" % (i, len(todo)), flush=True)
    ir.flush_queue()
    print("done")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
