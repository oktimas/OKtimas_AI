#!/usr/bin/env python
"""Build docs/repo911/CLONEMAP.json — a cached picture of every clone store.

Why: CloudStore mounts (G:…) answer directory listings over the network, so a
live scan inside brain.repo911_core made one clone_dir() call take minutes
(measured 2026-12-15). The map is generated here once per run and the core then
does pure dict lookups.

Usage: python scripts/repo911_clone_scan.py
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

OUT = ROOT / "docs" / "repo911" / "CLONEMAP.json"


def main() -> int:
    from brain import repo911_core as core

    roots = [Path("D:/OKTIMAS_REPOS"), Path("F:/OKTIMAS_REPOS_911"),
             Path("F:/OKTIMAS_REPOS"), Path("E:/OKTIMAS_REPOS")]
    data: dict = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "roots": {},
    }
    total = 0
    for root in roots:
        table: dict[str, str] = {}
        t0 = time.perf_counter()
        try:
            exists = root.is_dir()
        except OSError as exc:
            exists = False
            print(f"  {str(root):28} unmounted/unreadable ({str(exc)[:60]})")
        if exists:
            try:
                # listdir only (no nested scandir): 3,066 dirs on local D: took
                # 0.01 s; the old nested probe made a USB scan cost 165 s.
                with __import__("os").scandir(root) as it:
                    for entry in it:
                        try:
                            if entry.is_dir():
                                table[entry.name.lower()] = str(root / entry.name)
                        except OSError:
                            continue
            except OSError as exc:
                print(f"  {str(root):28} unreadable ({str(exc)[:60]})")
        dt = time.perf_counter() - t0
        if table:
            data["roots"][str(root)] = table
        total += len(table)
        print(f"  {str(root):28} {len(table):5} clones  ({dt:.1f}s)")

    OUT.write_text(json.dumps(data), encoding="utf-8")
    print(f"CLONEMAP -> {OUT} ({OUT.stat().st_size // 1024} KB, {total} clones)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
