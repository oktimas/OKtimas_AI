#!/usr/bin/env python3
"""Generate `brain/programme_lesson_650m.py` — the canonical slug list for batch 650m.

Only verified rows (direct or alias) enter the canon; a row with no upstream repo
stays out and is reported by `brain.user_batch_650m.unresolved()`.

    python scripts/gen_programme_lesson_650m.py
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650m as ub  # noqa: E402

OUT = ROOT / "brain" / "programme_lesson_650m.py"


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
        '"""User list #650m — Hassan\'s thirteenth repo batch (2026-12-16), generated.',
        "",
        "Dev tooling (python packaging, linters, profilers), office/PDF/spreadsheet,",
        "statistics, anomaly detection, recommenders, JS/TS frontend, Node backends,",
        "rich-text editors, calendars, Go/Rust/JVM/Ruby/PHP, terminals and CLI tooling,",
        "analytics, Postgres/Redis/Kafka/Kubernetes, networking and security scanners,",
        "payments, ERP/CRM/helpdesk, BaaS, IoT, media servers, gaming, awesome-* indexes.",
        "",
        "Source of truth: `brain/data/empire_user_list_650m.txt` (exact order, never",
        "renumbered).  Regenerate with `python scripts/gen_programme_lesson_650m.py`.",
        "",
        f"Slugs: {len(slugs)} (from {len(ub.rows())} rows; "
        f"{len(ub.unresolved())} rows have no verifiable upstream repo)",
        f"SHA-256 of the joined list: {digest}",
        '"""',
        "from __future__ import annotations",
        "",
        'LIST_ID = "650m"',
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
