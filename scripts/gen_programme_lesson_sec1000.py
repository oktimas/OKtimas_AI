#!/usr/bin/env python3
"""Generate `brain/programme_lesson_sec1000.py` from the verified rows of
Hassan's twelfth list (1000 cybersecurity repos).

Only rows with a verified upstream repo (direct or alias) enter the canon; rows
with no repo behind them stay reported in the evidence files and never become
canon entries.

Run: python scripts/gen_programme_lesson_sec1000.py [--check]
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "brain" / "programme_lesson_sec1000.py"


def render() -> str:
    from brain import user_batch_sec1000 as ub

    slugs = [r["slug"] for r in ub.repo_rows()]
    count = len(slugs)
    sha = hashlib.sha256("\n".join(slugs).encode("utf-8")).hexdigest()
    lines = [
        '"""User list #sec1000 — Hassan\'s twelfth repo batch (1000 cybersecurity',
        "rows, pasted 2026-12-13), generated.",
        "",
        "Source of truth: `brain/data/empire_user_list_sec1000.txt` (exact order,",
        "never renumbered).  Rows whose upstream repo does not exist stay out and",
        "are reported in `brain/data/empire_batch_sec1000_aliases.json`.",
        "Regenerate with `python scripts/gen_programme_lesson_sec1000.py`.",
        "",
        f"Slugs: {count}",
        f"SHA-256 of the joined list: {sha}",
        '"""',
        "from __future__ import annotations",
        "",
        'LIST_ID = "sec1000"',
        f"COUNT = {count}",
        f'SHA256 = "{sha}"',
        "",
        "LESSON_SLUGS: tuple[str, ...] = (",
    ]
    lines += ["    %r," % s for s in slugs]
    lines += [")", "", '__all__ = ["LESSON_SLUGS", "COUNT", "SHA256", "LIST_ID"]', ""]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    text = render()
    current = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
    if args.check:
        print("stale" if current != text else "clean")
        return 0 if current == text else 1
    OUT.write_text(text, encoding="utf-8")
    print("wrote %s" % OUT.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
