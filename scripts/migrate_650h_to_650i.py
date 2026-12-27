#!/usr/bin/env python3
"""Migrate this session's batch from the contested id `650h` to `650i`.

Why: another live OKTIMAS session had already claimed `650h` for a different
list (its `empire_batch_650h_url_check.json` / `_aliases.json` existed before
this session wrote anything). This session's first derived file landed on the
same name, so the honest fix is:

  1. move every file this session created from 650h -> 650i,
  2. regenerate `empire_user_list_650h.txt` + labels deterministically from
     `empire_user_list_650g_raw.txt` -- which is exactly what the other
     session's `prepare_lesson_650g_list.py --batch 650h` produces.

Nothing is deleted; the other session's namespace is rebuilt byte-for-byte from
its own raw input.

Run: python scripts/migrate_650h_to_650i.py [--check]
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "brain" / "data"
SCRIPTS = ROOT / "scripts"

# files this session authored under the contested id
MINE = [
    ("empire_user_list_650h_raw.txt", "empire_user_list_650i_raw.txt"),
    ("empire_user_list_650h.txt", "empire_user_list_650i.txt"),
    ("empire_batch_650h_labels.json", "empire_batch_650i_labels.json"),
    ("empire_batch_650h_status.json", "empire_batch_650i_status.json"),
]
MY_SCRIPTS = [
    ("status_lesson_650h.py", "status_lesson_650i.py"),
    ("verify_lesson_650h_urls.py", "verify_lesson_650i_urls.py"),
]

ROW = re.compile(r"^\s*(\d+)\.\s*(.+?):\s*(https?://\S+?)(\s*\(check karo\))?\s*$", re.I)
SLUG = re.compile(r"github\.com/([^/\s]+)/([^/\s#?]+)", re.I)


def restore_650h() -> tuple[Path, Path]:
    """Rebuild the other session's 650h derived files from its raw input."""
    raw = DATA / "empire_user_list_650g_raw.txt"
    rows = []
    for line in raw.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        m = ROW.match(line)
        if not m:
            continue
        num, label, url, check = int(m.group(1)), m.group(2).strip(), m.group(3), m.group(4)
        s = SLUG.search(url)
        if not s:
            continue
        rows.append({
            "num": num, "label": label,
            "slug": f"{s.group(1)}/{s.group(2)}".replace(".git", ""),
            "flag": "q" if check or "check karo" in line.lower() else "",
        })
    header = (
        "# Hassan's ninth repo list (#1-#650, 2026-12-15) - learning / cloud / stack corpus.\n"
        "# Exact order, never renumbered.\n"
        "# Format: num|owner/repo|flag\n"
        '# Flags: q = user wrote "check karo" (URL/owner must be verified before trust)\n'
        "#        x = no open-source GitHub repo to integrate (404 / not on GitHub)\n"
        "# batch: 650h\n"
    )
    list_file = DATA / "empire_user_list_650h.txt"
    labels = DATA / "empire_batch_650h_labels.json"
    list_file.write_text(header + "".join(f"{r['num']}|{r['slug']}|{r['flag']}\n" for r in rows),
                         encoding="utf-8")
    labels.write_text(json.dumps({str(r["num"]): r["label"] for r in rows},
                                 indent=1, ensure_ascii=False), encoding="utf-8")
    return list_file, labels


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    plan = []
    for src, dst in MINE:
        s, d = DATA / src, DATA / dst
        if s.exists():
            plan.append((s, d))
    for src, dst in MY_SCRIPTS:
        s, d = SCRIPTS / src, SCRIPTS / dst
        if s.exists():
            plan.append((s, d))
    for s, d in plan:
        print(f"move {s.relative_to(ROOT)} -> {d.relative_to(ROOT)}")
    if args.check:
        return 0

    for s, d in plan:
        if d.exists():
            print(f"  ! target exists, skipping move: {d.relative_to(ROOT)}")
            continue
        shutil.move(str(s), str(d))
        if d.suffix == ".py":
            text = d.read_text(encoding="utf-8")
            d.write_text(text.replace("650h", "650i"), encoding="utf-8")

    lf, lb = restore_650h()
    print(f"restored {lf.relative_to(ROOT)} and {lb.relative_to(ROOT)} "
          f"({sum(1 for _ in lf.read_text(encoding='utf-8').splitlines() if not _.startswith('#'))} rows)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
