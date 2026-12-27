# -*- coding: utf-8 -*-
"""Re-detect card licences from the local clones (offline, honest).

Why: `brain/data/repo_cards.json` ke kai cards purane naive matcher se bane the,
jo MPL-2.0 ko GPL-3.0 aur BSD-3-Clause ko BSD-2-Clause padhta tha. 600-list ke
audit me 40 aise ghalat labels mile (2026-12-10). Ye script har card ke local
clone ka LICENSE file dobara padhta hai — koi network nahi, koi guess nahi —
aur sirf tab likhta hai jab nateeja badla ho.

Usage:
  python scripts/fix_card_licenses_from_clones.py --check   # drift count only
  python scripts/fix_card_licenses_from_clones.py           # apply (atomic)
"""
import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain.license_detect import classify_file  # noqa: E402

CARDS = os.path.join(ROOT, "brain", "data", "repo_cards.json")
LICENSE_NAMES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING", "COPYING.md",
                 "LICENCE", "LICENSE-MIT", "LICENSE-APACHE", "LICENSE.rst")
SKIP_OLD = {"", "unknown", "unverified", "no_license_file", "unrecognised"}

# Auto-apply sirf woh tabdeeliyan jo matcher bug se hoti thin. Baqi (MIT <->
# Apache <-> BSD) manual review chahiye — ho sakta hai clone me bundled
# third-party LICENSE parh liya gaya ho ya dual-licence ho.
SAFE_TRANSITIONS = {
    ("GPL-3.0", "MPL-2.0"),
    ("BSD-2-Clause", "BSD-3-Clause"),
    ("GPL-3.0", "LGPL-3.0"),
}


def is_safe(old: str, new: str) -> bool:
    if old in SKIP_OLD:
        return True                      # pehle kuch nahi tha, ab proof hai
    return (old, new) in SAFE_TRANSITIONS


def find_license(clone_path):
    if not clone_path or not os.path.isdir(clone_path):
        return ""
    for name in LICENSE_NAMES:
        path = os.path.join(clone_path, name)
        if os.path.isfile(path):
            return path
    return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    with open(CARDS, encoding="utf-8") as fh:
        cards = json.load(fh)

    drift, review, checked, skipped = [], [], 0, 0
    for slug, card in cards.items():
        if not card.get("present"):
            skipped += 1
            continue
        path = find_license(card.get("clone_path") or "")
        if not path:
            skipped += 1
            continue
        checked += 1
        fresh = classify_file(path)
        old = (card.get("license") or {}).get("spdx") or ""
        if not fresh or fresh == old:
            continue
        if old in SKIP_OLD and fresh in SKIP_OLD:
            continue
        row = (slug, old, fresh, os.path.basename(path))
        (drift if is_safe(old, fresh) else review).append(row)

    for slug, old, new, name in drift[:60]:
        print("fix    %-46s %-14s -> %-14s (%s)" % (slug, old or "-", new, name))
    for slug, old, new, name in review[:40]:
        print("REVIEW %-46s %-14s -> %-14s (%s) — not auto-applied"
              % (slug, old or "-", new, name))
    print("checked=%d skipped=%d fix=%d review=%d"
          % (checked, skipped, len(drift), len(review)))

    if args.check:
        return 0
    if not drift:
        print("nothing to write")
        return 0
    for slug, _old, new, name in drift:
        card = cards[slug]
        lic = dict(card.get("license") or {})
        lic.update({"spdx": new, "file": lic.get("file") or name,
                    "correction": "re-detected offline 2026-12-10 with "
                                  "brain/license_detect.py (title-first matcher)"})
        card["license"] = lic
    tmp = CARDS + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(cards, fh, ensure_ascii=False, indent=1)
    os.replace(tmp, CARDS)
    print("wrote %d licence correction(s) to brain/data/repo_cards.json" % len(drift))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
