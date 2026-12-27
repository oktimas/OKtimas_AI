# -*- coding: utf-8 -*-
"""Rebuild brain/data/repo_cards.json from the append-only card log + disk.

Disaster recovery: the cards JSON was overwritten by a bad merge (2026-12-10).
`docs/REPO_CARD_LOG.md` has one line per successfully integrated repo:
    | date | slug | yes|no | licence | entry points | note |

For each slug (latest line wins):
  * mode "yes" -> scan the clone on disk (or keep minimal facts if it vanished)
  * mode "no"  -> metadata card with the licence/entry points from the log;
                  metadata_dir filled if F:/D:/OKTIMAS_REPOS_META has files

Usage: python scripts/rebuild_cards_from_log.py [--dry-run]
"""
import json
import os
import re
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

LOG = os.path.join(ROOT, "docs", "REPO_CARD_LOG.md")
CARDS = os.path.join(ROOT, "brain", "data", "repo_cards.json")
META_ROOTS = [r"F:\OKTIMAS_META", r"D:\OKTIMAS_REPOS_META"]
CLONE_ROOTS = [r"D:\OKTIMAS_REPOS", r"F:\OKTIMAS_REPOS"]

import integrate_repo as ir  # noqa: E402

LINE = re.compile(r"^\|\s*(\d{4}-\d{2}-\d{2} \d{2}:\d{2})\s*\|\s*([^|]+?)\s*\|\s*"
                  r"(yes|no|clone|metadata|none)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*(.*?)\s*\|\s*$")


def main():
    dry = "--dry-run" in sys.argv
    no_scan = "--no-scan" in sys.argv
    best = {}
    with open(LOG, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            m = LINE.match(line.rstrip("\n"))
            if not m:
                continue
            when, slug, mode, lic, entries, note = m.groups()
            slug = slug.strip().lower()
            mode = "clone" if mode in ("yes", "clone") else (
                "metadata" if mode in ("no", "metadata") else "none")
            best[slug] = {"when": when, "mode": mode, "license": lic.strip(),
                          "entry": [e for e in entries.replace(" ", "").split(",")
                                    if e and e != "-"],
                          "note": note.strip()}
    print("log rows parsed: %d unique slugs" % len(best), flush=True)

    cards = {}
    scanned = 0
    for i, (slug, rec) in enumerate(sorted(best.items()), 1):
        facts = {"slug": slug, "url": "https://github.com/" + slug,
                 "verified_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                 "rebuilt_from": "docs/REPO_CARD_LOG.md"}
        clone = ir.existing_clone(slug) if rec["mode"] == "clone" else ""
        meta_dir = ""
        for root in META_ROOTS:
            cand = os.path.join(root, slug.replace("/", "__"))
            if os.path.isdir(cand):
                meta_dir = cand
                break
        if clone and not no_scan:
            facts.update({"clone_path": clone, "present": True,
                          "metadata_only": False})
            try:
                facts.update(ir.scan(clone))
                scanned += 1
            except Exception as exc:  # noqa: BLE001
                facts.setdefault("license", {"spdx": rec["license"], "file": ""})
                facts["scan_error"] = str(exc)[:120]
        else:
            facts.update({"clone_path": "", "present": False,
                          "metadata_only": True, "metadata_dir": meta_dir,
                          "files": 0, "size_mb": 0, "languages": [],
                          "entry_points": rec["entry"], "test_dirs": [],
                          "head_commit": "",
                          "license": {"spdx": rec["license"] or "unknown",
                                      "file": ""}})
        cards[slug] = facts
        if i % 500 == 0:
            print("  rebuilt %d/%d" % (i, len(best)), flush=True)

    print("cards rebuilt: %d (scanned %d clones)" % (len(cards), scanned))
    if dry:
        return 0
    # keep the damaged file for forensics, then write the rebuilt one
    if os.path.exists(CARDS) and not os.path.exists(CARDS + ".damaged-2026-12-10"):
        os.replace(CARDS, CARDS + ".damaged-2026-12-10")
    tmp = CARDS + ".rebuild.tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(cards, fh, ensure_ascii=False, indent=0, sort_keys=True)
    os.replace(tmp, CARDS)
    with open(os.path.join(ROOT, "brain", "data", "repo_cards.journal.jsonl"),
              "a", encoding="utf-8") as fh:
        for slug, facts in cards.items():
            fh.write(json.dumps({"slug": slug, "facts": facts},
                                ensure_ascii=False) + "\n")
    print("wrote", CARDS)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
