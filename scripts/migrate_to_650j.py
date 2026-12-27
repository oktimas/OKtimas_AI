#!/usr/bin/env python3
"""Move this session's artefacts out of contested batch ids into `650j`.

Facts measured on disk (2026-12-16 01:05 PKT), not guesses:

  * `empire_user_list_650h.txt`  -> rebuilt from 650g_raw by the owner session's
    own prepare script; left untouched by this script.
  * `empire_user_list_650i.txt`, `empire_batch_650i_url_check.json`,
    `empire_batch_650i_aliases.json` -> owned by a third session (their first
    row is `langchain-ai/langgraph-checkpoint-postgres`), never touched.
  * `empire_user_list_650i_raw.txt`, `empire_batch_650i_labels.json`,
    `empire_batch_650i_status.json` -> authored by THIS session (timestamps
    00:26 / 00:30 / 00:32) and therefore pollution in someone else's namespace.

This script relocates only this session's files. Nothing is deleted: anything
that already exists at the destination is copied to `_quarantine/` first.

Run: python scripts/migrate_to_650j.py [--check]
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "brain" / "data"
SCRIPTS = ROOT / "scripts"
QUAR = ROOT / "_quarantine" / "batch_id_collision_2026-12-16"

# this session's files: old path -> new path
MOVES = [
    (DATA / "empire_user_list_650i_raw.txt", DATA / "empire_user_list_650j_raw.txt"),
    (DATA / "empire_batch_650i_labels.json", DATA / "empire_batch_650j_labels.json"),
    (DATA / "empire_batch_650i_status.json", DATA / "empire_batch_650j_status.json"),
]

# files owned by other sessions -- asserted untouched
OTHERS = [
    DATA / "empire_user_list_650h.txt",
    DATA / "empire_batch_650h_labels.json",
    DATA / "empire_user_list_650i.txt",
    DATA / "empire_batch_650i_url_check.json",
    DATA / "empire_batch_650i_aliases.json",
]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    print("== other sessions' files (must stay) ==")
    for p in OTHERS:
        st = "OK" if p.exists() else "MISSING"
        size = p.stat().st_size if p.exists() else 0
        print(f"  {st:8s} {p.name} ({size} bytes)")

    print("== this session's moves ==")
    todo = []
    for src, dst in MOVES:
        if not src.exists():
            print(f"  skip (absent)  {src.name}")
            continue
        print(f"  move  {src.name} -> {dst.name}")
        todo.append((src, dst))

    if args.check:
        return 0

    QUAR.mkdir(parents=True, exist_ok=True)
    manifest = []
    for src, dst in todo:
        if dst.exists():
            q = QUAR / dst.name
            shutil.move(str(dst), str(q))
            manifest.append({"quarantined": str(q), "reason": "pre-existing at destination"})
        shutil.move(str(src), str(dst))
        manifest.append({"from": str(src), "to": str(dst)})

    (QUAR / "move_manifest.json").write_text(
        json.dumps({"at": datetime.now().astimezone().isoformat(timespec="seconds"),
                    "moves": manifest}, indent=1), encoding="utf-8")
    print(f"done; manifest -> {QUAR}")

    print("== after ==")
    for p in OTHERS:
        print(f"  {'OK' if p.exists() else 'MISSING':8s} {p.name}")
    for _, dst in MOVES:
        print(f"  {'OK' if dst.exists() else 'MISSING':8s} {dst.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
