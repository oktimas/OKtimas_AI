# -*- coding: utf-8 -*-
"""Rebuild repo cards from the clones already on disk (offline, no network).

Kyun
    2026-12-10 ko kai sessions/agents ek hi waqt `brain/data/repo_cards.json`
    par likh rahe the aur file chhoti hoti chali gayi (2919 -> 127 cards).
    Cards *derived* data hain — inhe clone dirs se dobara banaya ja sakta hai
    bina internet ke. Ye script wahi karta hai.

Safety
    * koi network nahi
    * **shrink guard**: naya set agar purane se chhota hai to likhta nahi
      (data loss dubara nahi)
    * atomic replace (`.tmp` + os.replace)
    * lock-aware: agar `repo_cards.lock` ka pid zinda hai to sirf snapshot
      likhta hai (`--snapshot`), shared file ko chhoota nahi

Usage
  python scripts/rebuild_cards_from_clones.py --check     # sirf gino
  python scripts/rebuild_cards_from_clones.py             # cards likho
  python scripts/rebuild_cards_from_clones.py --snapshot brain/data/repo_cards.rebuild.json
"""
import argparse
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

import integrate_repo as ir  # noqa: E402

CARDS = os.path.join(ROOT, "brain", "data", "repo_cards.json")
LOCK = os.path.join(ROOT, "brain", "data", "repo_cards.lock")
SNAPSHOT = os.path.join(ROOT, "brain", "data", "repo_cards.rebuild.json")


def alive(pid):
    try:
        os.kill(int(pid), 0)
        return True
    except Exception:  # noqa: BLE001
        return False


def lock_held_by_live_process():
    if not os.path.exists(LOCK):
        return False
    try:
        pid = open(LOCK, encoding="utf-8").read().strip() or "0"
    except OSError:
        return False
    return alive(pid)


def clone_dirs():
    """Every `<owner>__<repo>` dir in the configured clone roots."""
    out = []
    for root in ir.CLONE_ROOTS:
        if not os.path.isdir(root):
            continue
        try:
            names = os.listdir(root)
        except OSError:
            continue
        for name in names:
            if "__" not in name:
                continue
            path = os.path.join(root, name)
            if not os.path.isdir(path):
                continue
            owner, _, repo = name.partition("__")
            if not owner or not repo:
                continue
            out.append((("%s/%s" % (owner, repo)).lower(), path))
    return out


def build_card(slug, path):
    facts = {"slug": slug, "url": "https://github.com/" + slug,
             "clone_path": path, "present": True,
             "verified_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
             "source": "rebuild_from_clones_2026-12-10"}
    try:
        facts.update(ir.scan(path))
    except Exception as exc:  # noqa: BLE001
        facts["scan_error"] = str(exc)[:160]
    facts["present"] = os.path.isdir(path)
    facts["metadata_only"] = False
    return facts


def load(path):
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {}
    except Exception:  # noqa: BLE001
        return {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--snapshot", default=SNAPSHOT)
    ap.add_argument("--force", action="store_true",
                    help="live lock ke bawajood shared file likho (aakhri rasta)")
    args = ap.parse_args()

    dirs = clone_dirs()
    print("clone dirs found: %d" % len(dirs), flush=True)

    # Streaming journal: har card turant append hota hai, is liye process mar
    # bhi jaye to kaam zaya nahi hota aur dobara chalane par resume hota hai.
    journal = args.snapshot + "l"
    rebuilt = {}
    if os.path.exists(journal):
        with open(journal, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    card = json.loads(line)
                except Exception:  # noqa: BLE001
                    continue
                if card.get("slug"):
                    rebuilt[card["slug"]] = card
        print("resumed from journal: %d cards" % len(rebuilt), flush=True)

    with open(journal, "a", encoding="utf-8") as jh:
        for i, (slug, path) in enumerate(dirs, 1):
            if slug in rebuilt:
                continue
            card = build_card(slug, path)
            rebuilt[slug] = card
            jh.write(json.dumps(card, ensure_ascii=False) + "\n")
            jh.flush()
            if i % 200 == 0 or i == len(dirs):
                print("  scanned %d/%d (journal %d)" % (i, len(dirs), len(rebuilt)),
                      flush=True)

    current = load(CARDS)
    merged = dict(current)
    merged.update(rebuilt)          # disk truth jeet ti hai (present cards)

    gained = len(merged) - len(current)
    print("current cards=%d rebuilt=%d merged=%d (gain %d)"
          % (len(current), len(rebuilt), len(merged), gained))

    if args.check:
        return 0

    with open(args.snapshot, "w", encoding="utf-8") as fh:
        json.dump(merged, fh, ensure_ascii=False, indent=1)
    print("snapshot written:", args.snapshot)

    locked = lock_held_by_live_process()
    if locked and not args.force:
        print("another integrate run holds the lock -> shared file NOT touched "
              "(snapshot only). Re-run later or pass --force.")
        return 0
    if len(merged) < len(current) and not args.force:
        print("REFUSED: merged set chhota hai (shrink guard)")
        return 1
    # 2026-12-10 incident #2: agar current file parse hi na ho (0 cards) magar
    # file bari ho, to wo mid-write/corrupt hai — us par likhna data loss hai.
    try:
        size = os.path.getsize(CARDS)
    except OSError:
        size = 0
    if not current and size > 1000 and not args.force:
        print("REFUSED: current repo_cards.json parse nahi hui (%d bytes) — "
              "pehle scripts/restore_cards_from_journal.py chalao, ya --force"
              % size)
        return 1

    tmp = CARDS + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(merged, fh, ensure_ascii=False, indent=1)
    os.replace(tmp, CARDS)
    print("cards written: %d entries" % len(merged))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
