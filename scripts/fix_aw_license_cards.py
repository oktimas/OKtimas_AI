# -*- coding: utf-8 -*-
"""Correct the ActivityWatch licence facts in brain/data/repo_cards.json.

Why: the cards for `activitywatch/aw-webui` and `activitywatch/aw-server` said
GPL-3.0. Upstream truth (checked 2026-12-10) is **MPL-2.0**:

  * local clone `LICENSE.txt` first line = "Mozilla Public License Version 2.0"
  * GitHub API `license.spdx_id` = "MPL-2.0" for both repos

Idempotent: re-running on already-correct cards changes nothing.

Usage: python scripts/fix_aw_license_cards.py [--check]
"""
import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARDS = os.path.join(ROOT, "brain", "data", "repo_cards.json")

FIXES = {
    "activitywatch/aw-webui": ("MPL-2.0", "LICENSE.txt"),
    "activitywatch/aw-server": ("MPL-2.0", "LICENSE.txt"),
    "activitywatch/activitywatch": ("MPL-2.0", "LICENSE.txt"),
}
NOTE = ("corrected 2026-12-10: LICENSE.txt + GitHub API license.spdx_id = MPL-2.0 "
        "(earlier card said GPL-3.0; MPL text mentions GNU GPL in §3.3, which the "
        "old naive matcher read as GPL-3.0)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true",
                    help="only report drift, do not write")
    args = ap.parse_args()

    with open(CARDS, encoding="utf-8") as fh:
        cards = json.load(fh)

    changed = []
    for slug, (spdx, lic_file) in FIXES.items():
        card = cards.get(slug)
        if not card:
            print("MISSING card: %s" % slug)
            continue
        lic = card.get("license") or {}
        if lic.get("spdx") == spdx and lic.get("correction") == NOTE:
            print("ok      %s (%s)" % (slug, spdx))
            continue
        changed.append((slug, lic.get("spdx"), spdx))
        if not args.check:
            card["license"] = {"spdx": spdx, "file": lic.get("file") or lic_file,
                               "correction": NOTE}

    for slug, old, new in changed:
        print("drift   %s: %s -> %s" % (slug, old, new))

    if args.check:
        print("check only: %d card(s) need correction" % len(changed))
        return 0
    if not changed:
        print("nothing to write")
        return 0
    tmp = CARDS + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(cards, fh, ensure_ascii=False, indent=1)
    os.replace(tmp, CARDS)
    print("wrote %d correction(s) to brain/data/repo_cards.json" % len(changed))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
