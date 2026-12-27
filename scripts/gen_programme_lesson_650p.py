#!/usr/bin/env python3
"""Generate `brain/programme_lesson_650p.py` from Hassan's "-pro" list.

Same pattern as #948 / #920 / #650c: the slugs the user asked for live in their
own immutable module with a SHA-256 fingerprint, and `brain/programme_canon.py`
appends them to the canonical programme (deduped, order preserved).

Only *resolved* rows are emitted (direct slug or verified alias).  The two rows
with no verifiable upstream repo stay in the list file, counted and reported,
but are not part of the programme.

Run: python scripts/gen_programme_lesson_650p.py
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650p as ub  # noqa: E402

OUT = ROOT / "brain" / "programme_lesson_650p.py"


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
        '"""User list #650p — Hassan\'s "-pro" repo batch (2026-12-18), generated.',
        "",
        "Agent frameworks / coding agents / RAG + memory / vector + graph search /",
        "eval + safety / python + JS + Go + Rust + JVM + PHP + Ruby stacks /",
        "databases + data platforms / devops + kubernetes / security + identity /",
        "fintech + commerce / telephony + speech + notification / IoT + robotics /",
        "media + GIS + CAD + science + health + education.",
        "",
        "Source of truth: `brain/data/empire_user_list_650p.txt` (exact order, never",
        "renumbered).  Regenerate with `python scripts/gen_programme_lesson_650p.py`.",
        "",
        f"Slugs: {len(slugs)} (from {len(ub.rows())} rows; "
        f"{len(ub.unresolved())} rows have no verifiable upstream repo)",
        f"SHA-256 of the joined list: {digest}",
        '"""',
        "from __future__ import annotations",
        "",
        'LIST_ID = "650p"',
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
