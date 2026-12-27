# -*- coding: utf-8 -*-
"""Build repo cards from the clone journal (no filesystem scan).

Kyun
    2026-12-16: extra drives (G..Y) par har `os.path.exists` seconds leta hai —
    2450 dirs scan karna ghanton ka kaam tha. Clone journal ke paas pehle se
    pata hai kaunsa repo kahan clone hua. Is liye card journal se banta hai:

        present: true   (clone hua — journal ka jawab)
        scan_mode: "journal-only"  (contents verify nahi hue)

Ye imaandaar hai: card jhooth nahi bolta ke scan hua; sirf itna kehta hai ke
clone maujood hai. Jab kisi repo ki asli files chahiye (spec/routes), us waqt
targeted read hota hai.
"""
import argparse
import glob
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARDS = os.path.join(ROOT, "brain", "data", "repo_cards.json")
JOURNALS = sorted(glob.glob(os.path.join(ROOT, "docs", "*clone_journal*.jsonl")))


def load(path, default):
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else default
    except Exception:  # noqa: BLE001
        return default


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    entries = {}
    for path in JOURNALS:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                except Exception:  # noqa: BLE001
                    continue
                if rec.get("ok") and rec.get("path"):
                    entries[rec["repo"].lower()] = rec

    cards = load(CARDS, {})
    added = 0
    for slug, rec in entries.items():
        cur = cards.get(slug) or {}
        if cur.get("present"):
            continue
        cards[slug] = {
            "slug": slug,
            "url": "https://github.com/" + slug,
            "clone_path": rec["path"],
            "present": True,
            "metadata_only": False,
            "scan_mode": "journal-only",
            "note": "clone journal se (contents scan nahi hua) — clone %s"
                    % rec.get("note", ""),
            "verified_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "source": "cards_from_clone_journal",
        }
        added += 1

    present = sum(1 for v in cards.values() if v.get("present"))
    print("journal successes: %d | cards before: %d | added: %d | now %d (%d present)"
          % (len(entries), len(cards) - added, added, len(cards), present))
    if args.check:
        return 0
    if not added:
        print("nothing to add")
        return 0
    tmp = CARDS + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(cards, fh, ensure_ascii=False, indent=1)
    # Doosre writers file ko open rakhte hain -> retry with backoff
    last = None
    for attempt in range(10):
        try:
            os.replace(tmp, CARDS)
            print("wrote", CARDS)
            return 0
        except PermissionError as exc:
            last = exc
            time.sleep(2 + attempt)
    alt = os.path.join(os.path.dirname(CARDS), "repo_cards.journal_merge.json")
    os.replace(tmp, alt)
    print("shared file busy (%s) — merge likha: %s" % (last, alt))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
