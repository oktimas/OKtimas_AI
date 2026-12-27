# -*- coding: utf-8 -*-
"""Targeted licence recheck for the 600-repo list (2026-12-10).

Why: `batch14_license_check.py` ka purana matcher poore file text par regex
chalata tha, is liye
  * MPL-2.0 -> GPL-3.0  (MPL ka §3.3 "GNU General Public License, Version 3" ka
    zikr karta hai)
  * BSD-3-Clause -> BSD-2-Clause  ("Neither the name" 400-char window ke bahar)
ban jata tha. Matcher fix ho chuka hai; ab sirf **mashkook** rows dobara check
hoti hain (GPL-3.0 / BSD-2-Clause / unrecognised), aur result ek hi baar me
atomic replace se audit file me jata hai — beech me crash ho to purana file
safe rehta hai.

Usage:
  python scripts/batch14_license_recheck.py            # live recheck + merge
  python scripts/batch14_license_recheck.py --dry-run  # sirf list dikhao
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import batch14_license_check as base  # noqa: E402

AUDIT = os.path.join(ROOT, "brain", "data", "batch14_license_check.jsonl")
SUSPECT = {"GPL-3.0", "BSD-2-Clause", "unrecognised"}


def load_audit():
    rows = []
    with open(AUDIT, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def recheck(path):
    """Fetch licence files for one repo with the fixed classifier."""
    for branch in base.BRANCHES:
        for name in base.FILES:
            url = "https://raw.githubusercontent.com/%s/%s/%s" % (path, branch, name)
            text = base.get(url)
            if text and len(text) > 60:
                spdx = base.classify(text)
                if spdx:
                    return {"file": name + "@" + branch, "spdx": spdx,
                            "evidence": " ".join(text[:120].split())}
    return {"file": "", "spdx": "", "evidence": ""}


def main():
    dry = "--dry-run" in sys.argv
    everything = "--all" in sys.argv
    rows = load_audit()
    todo = rows if everything else [r for r in rows if r.get("spdx") in SUSPECT]
    print("rows=%d suspect=%d dry=%s all=%s" % (len(rows), len(todo), dry,
                                                everything), flush=True)
    if dry:
        for r in todo[:40]:
            print("  %-45s %s" % (r["path"], r["spdx"]))
        return 0

    changed = []
    for i, rec in enumerate(todo, 1):
        fresh = recheck(rec["path"])
        if fresh["spdx"] and fresh["spdx"] != rec.get("spdx"):
            changed.append((rec["path"], rec.get("spdx"), fresh["spdx"]))
            rec["spdx"] = fresh["spdx"]
            rec["file"] = fresh["file"]
            rec["ok"] = True
        elif fresh["spdx"] == rec.get("spdx") and fresh["evidence"]:
            rec["file"] = rec.get("file") or fresh["file"]
        if fresh.get("evidence"):
            rec["evidence"] = fresh["evidence"]
        if i % 10 == 0 or i == len(todo):
            print("[%d/%d] %s -> %s (changed so far %d)"
                  % (i, len(todo), rec["path"], rec.get("spdx"), len(changed)),
                  flush=True)

    tmp = AUDIT + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        for rec in rows:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    os.replace(tmp, AUDIT)
    print("corrections: %d" % len(changed))
    for path, old, new in changed:
        print("  %-45s %s -> %s" % (path, old, new))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
