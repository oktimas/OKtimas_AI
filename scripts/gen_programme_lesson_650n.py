#!/usr/bin/env python3
"""Generate `brain/programme_lesson_650n.py` — canonical slug list for 650n.

Only verified rows (direct or alias) enter the canon; a row with no upstream repo
stays out and is reported by `brain.user_batch_650n.unresolved()`.

    python scripts/gen_programme_lesson_650n.py
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650n as ub  # noqa: E402

OUT = ROOT / "brain" / "programme_lesson_650n.py"


def main() -> int:
    seen: set[str] = set()
    slugs: list[str] = []
    for row in ub.repo_rows():
        key = row["slug"].lower()
        if key in seen:
            continue
        seen.add(key)
        slugs.append(row["slug"])
    digest = hashlib.sha256("\n".join(slugs).encode("utf-8")).hexdigest()

    lines = [
        '"""User list #650n — Hassan\'s 650n repo batch (2026-12-19), generated.',
        "",
        "AI agents, agent skills, MCP servers, frameworks, CLIs/desktop apps,",
        "benchmarks and awesome-* indexes (500 pasted URLs).",
        "",
        "Source of truth: `brain/data/empire_user_list_650n.txt` (exact order, never",
        "renumbered).  Regenerate with `python scripts/gen_programme_lesson_650n.py`.",
        "",
        f"Slugs: {len(slugs)} (from {len(ub.rows())} rows; "
        f"{len(ub.unresolved())} rows have no verifiable upstream repo)",
        f"SHA-256 of the joined list: {digest}",
        '"""',
        "from __future__ import annotations",
        "",
        'LIST_ID = "650n"',
        f"COUNT = {len(slugs)}",
        f'SHA256 = "{digest}"',
        "",
        "LESSON_SLUGS: tuple[str, ...] = (",
    ]
    lines += [f"    {s!r}," for s in slugs]
    lines += [")", "", '__all__ = ["LIST_ID", "COUNT", "SHA256", "LESSON_SLUGS"]', ""]
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {OUT.name}: {len(slugs)} slugs, sha256={digest[:16]}…")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
