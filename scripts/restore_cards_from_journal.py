# -*- coding: utf-8 -*-
"""Restore `repo_cards.json` from the append-only card journal.

Kyun
    2026-12-10: kai writers ne ek hi `repo_cards.json` par likha aur file chhoti
    hoti gayi. Magar writers `brain/data/repo_cards.journal.jsonl` me
    append-only history bhi likhte hain ("slug" + "facts"). Us journal se cards
    dubara banaye ja sakte hain — last record jeetta hai.

Rules
    * journal = history (last-wins), clone rebuild snapshot = disk truth on top
    * atomic replace, `--check` par kuch nahi likhta
    * guard: naya set purane se chhota ho to refuse (jab tak --force nahi)

Usage
  python scripts/restore_cards_from_journal.py --check
  python scripts/restore_cards_from_journal.py
"""
import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARDS = os.path.join(ROOT, "brain", "data", "repo_cards.json")
JOURNAL = os.path.join(ROOT, "brain", "data", "repo_cards.journal.jsonl")
REBUILD = os.path.join(ROOT, "brain", "data", "repo_cards.rebuild.json")


def read_journal(path):
    hist = {}
    bad = 0
    if not os.path.exists(path):
        return hist, bad
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except Exception:  # noqa: BLE001
                bad += 1
                continue
            slug = rec.get("slug") or rec.get("key")
            facts = rec.get("facts") or {}
            if slug and isinstance(facts, dict):
                hist[str(slug).lower()] = facts
    return hist, bad


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else default
    except Exception:  # noqa: BLE001
        return default


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    hist, bad = read_journal(JOURNAL)
    current = load_json(CARDS, {})
    rebuilt = load_json(REBUILD, {})

    merged = dict(hist)
    for slug, facts in current.items():
        merged.setdefault(slug.lower(), facts)
    for slug, facts in rebuilt.items():
        if facts.get("present"):
            merged[slug.lower()] = {**merged.get(slug.lower(), {}), **facts}

    present = sum(1 for v in merged.values() if v.get("present"))
    print("journal: %d unique (bad lines %d)" % (len(hist), bad))
    print("current file: %d | clone rebuild: %d" % (len(current), len(rebuilt)))
    print("merged: %d cards (%d with clone on disk)" % (len(merged), present))

    if args.check:
        return 0
    if not merged:
        print("REFUSED: merged empty")
        return 1
    if len(merged) < len(current) and not args.force:
        print("REFUSED: merged (%d) < current (%d); --force needed"
              % (len(merged), len(current)))
        return 1
    tmp = CARDS + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(merged, fh, ensure_ascii=False, indent=1)
    os.replace(tmp, CARDS)
    print("wrote %d cards -> %s" % (len(merged), CARDS))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
