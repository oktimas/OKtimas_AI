#!/usr/bin/env python3
"""Finish the move to batch `650j`: scripts + derived list, correct header.

The previous migration skipped two scripts because a third session already had
files named `status_lesson_650i.py` / `verify_lesson_650i_urls.py`. Those are
that session's; this session's copies still sat under the `650h` names, which
belong to yet another session. This script moves only this session's copies.

Run: python scripts/finalise_650j.py [--check]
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
QUAR = ROOT / "_quarantine" / "batch_id_collision_2026-12-16"

BATCH = "650j"
RAW = DATA / f"empire_user_list_{BATCH}_raw.txt"
LIST = DATA / f"empire_user_list_{BATCH}.txt"
LABELS = DATA / f"empire_batch_{BATCH}_labels.json"

SCRIPT_MOVES = [
    (SCRIPTS / "status_lesson_650h.py", SCRIPTS / f"status_lesson_{BATCH}.py"),
    (SCRIPTS / "verify_lesson_650h_urls.py", SCRIPTS / f"verify_lesson_{BATCH}_urls.py"),
]

HEADER = (
    "# Hassan's repo list #12 (#1-#650, 2026-12-16) - AI/ML frameworks, inference\n"
    "# servers, agent frameworks, web/API stacks, Go/Rust/Java/PHP, K8s/observability,\n"
    "# IaC, databases, messaging, security, fintech, ERP/CRM, RTC, robotics, GIS/CAD,\n"
    "# science, MLOps, BI, editors and docs tooling.\n"
    "# Exact order, never renumbered.\n"
    "# Format: num|owner/repo|flag\n"
    '# Flags: q = user wrote "check karo" (URL/owner must be verified before trust)\n'
    "#        x = no open-source GitHub repo to integrate (404 / not on GitHub)\n"
    f"# batch: {BATCH}  (650g/650h/650i were already taken by concurrent sessions)\n"
)

ROW = re.compile(r"^\s*(\d+)\.\s*(.+?):\s*(https?://\S+?)(\s*\(check karo\))?\s*$", re.I)
SLUG = re.compile(r"github\.com/([^/\s]+)/([^/\s#?]+)", re.I)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    # 1) scripts
    for src, dst in SCRIPT_MOVES:
        state = "move" if src.exists() and not dst.exists() else (
            "skip" if not src.exists() else "BLOCKED (dest exists)")
        print(f"{state:22s} {src.name} -> {dst.name}")
        if args.check or state != "move":
            continue
        text = src.read_text(encoding="utf-8")
        text = text.replace("650h", BATCH).replace("650i", BATCH)
        dst.write_text(text, encoding="utf-8")
        QUAR.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(QUAR / src.name))

    # 2) derived list + labels from this session's raw
    rows, problems = [], []
    for line in RAW.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        m = ROW.match(line)
        if not m:
            problems.append(line[:100])
            continue
        num, label, url, check = int(m.group(1)), m.group(2).strip(), m.group(3), m.group(4)
        s = SLUG.search(url)
        if not s:
            problems.append(f"row {num}: {url}")
            continue
        rows.append({"num": num, "label": label,
                     "slug": f"{s.group(1)}/{s.group(2)}".replace(".git", ""),
                     "flag": "q" if check or "check karo" in line.lower() else ""})
    print(f"rows {len(rows)}  problems {len(problems)}")
    for p in problems[:5]:
        print("  !", p)
    if args.check:
        return 0

    LIST.write_text(HEADER + "".join(f"{r['num']}|{r['slug']}|{r['flag']}\n" for r in rows),
                    encoding="utf-8")
    LABELS.write_text(json.dumps({str(r["num"]): r["label"] for r in rows},
                                 indent=1, ensure_ascii=False), encoding="utf-8")
    q = sum(1 for r in rows if r["flag"] == "q")
    print(f"wrote {LIST.relative_to(ROOT)} ({len(rows)} rows, {q} q-flags) and labels")
    return 0


if __name__ == "__main__":
    sys.exit(main())
