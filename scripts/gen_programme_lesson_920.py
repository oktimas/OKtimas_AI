#!/usr/bin/env python3
"""Generate `brain/programme_lesson_920.py` from Hassan's seventh list.

Exactly the #948 / #905 pattern: the slugs the user asked for live in their own
immutable module with a SHA-256 fingerprint, and `brain/programme_canon.py`
appends them to the canonical programme (deduped, order preserved).

Run: python scripts/gen_programme_lesson_920.py
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_920 as ub  # noqa: E402

OUT = ROOT / "brain" / "programme_lesson_920.py"


def main() -> int:
    slugs: list[str] = []
    seen: set[str] = set()
    for row in ub.repo_rows():
        slug = row["slug"]
        key = slug.lower()
        if key in seen:
            continue
        seen.add(key)
        slugs.append(slug)
    digest = hashlib.sha256("\n".join(slugs).encode("utf-8")).hexdigest()
    lines = [
        '"""User list #920 — Hassan\'s seventh repo batch (2026-12-10), generated.',
        "",
        "Source of truth: `brain/data/empire_user_list_920.txt` (exact order, never",
        "renumbered).  Regenerate with `python scripts/gen_programme_lesson_920.py`.",
        "",
        f"Slugs: {len(slugs)}",
        f"SHA-256 of the joined list: {digest}",
        '"""',
        "from __future__ import annotations",
        "",
        'LIST_ID = "920"',
        f"COUNT = {len(slugs)}",
        f'SHA256 = "{digest}"',
        "",
        "LESSON_SLUGS: tuple[str, ...] = (",
    ]
    lines += [f"    {slug!r}," for slug in slugs]
    lines += [")", "", '__all__ = ["LIST_ID", "COUNT", "SHA256", "LESSON_SLUGS"]', ""]
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {OUT} ({len(slugs)} slugs, sha256={digest[:16]}...)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
