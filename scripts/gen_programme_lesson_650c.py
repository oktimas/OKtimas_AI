#!/usr/bin/env python3
"""Generate `brain/programme_lesson_650c.py` from Hassan's eighth list.

Exactly the #948 / #905 / #920 pattern: the slugs the user asked for live in
their own immutable module with a SHA-256 fingerprint, and
`brain/programme_canon.py` appends them to the canonical programme (deduped,
order preserved).

Only *resolved* rows are emitted (direct slug or verified label alias).  Rows
with no verifiable upstream repo stay in the list file, counted and reported,
but are not part of the programme.

Run: python scripts/gen_programme_lesson_650c.py
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650c as ub  # noqa: E402

OUT = ROOT / "brain" / "programme_lesson_650c.py"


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
        '"""User list #650c — Hassan\'s eighth repo batch (2026-12-10), generated.',
        "",
        "AI serving / gateway / SDK / training / eval / RAG / vector / memory / MCP /",
        "workflow / data / BI / ERP / commerce / CRM / booking / email / bot /",
        "analytics / flags / observability / health / education / civic / image /",
        "video / voice / automation / testing / notification / 3D / robotics / IoT /",
        "media / photo / games / mobile / network.",
        "",
        "Source of truth: `brain/data/empire_user_list_650c.txt` (exact order, never",
        "renumbered).  Regenerate with `python scripts/gen_programme_lesson_650c.py`.",
        "",
        f"Slugs: {len(slugs)} (from {len(ub.rows())} rows; "
        f"{len(ub.unresolved())} rows have no verifiable upstream repo)",
        f"SHA-256 of the joined list: {digest}",
        '"""',
        "from __future__ import annotations",
        "",
        'LIST_ID = "650c"',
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
