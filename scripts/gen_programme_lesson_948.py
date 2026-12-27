"""Generate `brain/programme_lesson_948.py` — canonical bit of the 948 list.

`brain.programme_canon.canonical_slugs()` appends these after the anchor and the
earlier approved batches, deduping case-insensitively — so a repo that appears
in several of Hassan's lists keeps its first position and is never integrated
twice.

    python scripts/gen_programme_lesson_948.py --check
    python scripts/gen_programme_lesson_948.py
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_948 as ub  # noqa: E402

OUT = ROOT / "brain" / "programme_lesson_948.py"


def slugs() -> list:
    seen = set()
    out = []
    for row in ub.repo_rows():
        key = row["slug_lower"]
        if key in seen:
            continue
        seen.add(key)
        out.append(row["slug"])
    return out


def render() -> str:
    rows = slugs()
    digest = hashlib.sha256("\n".join(r.lower() for r in rows).encode("utf-8")).hexdigest()
    lines = [
        '"""User list #948 — Hassan\'s fifth repo batch (2026-12-10), generated.',
        "",
        "Source of truth: `brain/data/empire_user_list_948.txt` (exact order, never",
        "renumbered).  Regenerate with `python scripts/gen_programme_lesson_948.py`.",
        "",
        "Slugs: %d" % len(rows),
        "SHA-256 of the joined list: %s" % digest,
        '"""',
        "from __future__ import annotations",
        "",
        'LIST_ID = "948"',
        "COUNT = %d" % len(rows),
        'SHA256 = "%s"' % digest,
        "",
        "LESSON_SLUGS: tuple[str, ...] = (",
    ]
    for slug in rows:
        lines.append("    %r," % slug)
    lines.append(")")
    lines.append("")
    lines.append("__all__ = [\"LESSON_SLUGS\", \"COUNT\", \"SHA256\", \"LIST_ID\"]")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    text = render()
    current = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
    if current == text:
        print("programme-948 up to date (%d slugs)" % len(slugs()))
        return 0
    if args.check:
        print("programme-948 STALE (%d slugs)" % len(slugs()))
        return 1
    OUT.write_text(text, encoding="utf-8")
    print("wrote %s (%d slugs)" % (OUT.name, len(slugs())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
