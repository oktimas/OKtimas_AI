"""Generate `brain/programme_lesson_905.py` from the exact user list.

The list file (`brain/data/empire_user_list_905.txt`) is the only source of
truth; this generator never invents or renumbers a row.  Rows flagged `x` are
not repos and are excluded; duplicate slugs keep their first occurrence.

    python scripts/gen_programme_lesson_905.py --check
    python scripts/gen_programme_lesson_905.py
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_905 as ub  # noqa: E402

OUT = ROOT / "brain" / "programme_lesson_905.py"


def _slugs() -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for row in ub.repo_rows():
        key = row["slug_lower"]
        if key in seen:
            continue
        seen.add(key)
        out.append(row["slug"])
    return out


def render() -> str:
    slugs = _slugs()
    digest = hashlib.sha256("\n".join(slugs).encode("utf-8")).hexdigest()
    lines = [
        '"""User list #905 — Hassan\'s sixth repo batch (2026-12-10), generated.',
        "",
        "Source of truth: `brain/data/empire_user_list_905.txt` (exact order, never",
        "renumbered).  Regenerate with `python scripts/gen_programme_lesson_905.py`.",
        "",
        "`brain.programme_canon.canonical_slugs()` appends these after the 550 anchor",
        "and every earlier approved batch, deduping case-insensitively — so a repo",
        "that was already requested keeps its original position and is never",
        "integrated twice.",
        "",
        "Slugs: %d" % len(slugs),
        "SHA-256 of the joined list: %s" % digest,
        '"""',
        "from __future__ import annotations",
        "",
        'LIST_ID = "905"',
        "COUNT = %d" % len(slugs),
        'SHA256 = "%s"' % digest,
        "",
        "LESSON_SLUGS: tuple[str, ...] = (",
    ]
    lines.extend("    %r," % slug for slug in slugs)
    lines.append(")")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    text = render()
    current = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
    if current == text:
        print("programme-905 up to date (%d slugs)" % len(_slugs()))
        return 0
    if args.check:
        print("programme-905 STALE (%d slugs)" % len(_slugs()))
        return 1
    OUT.write_text(text, encoding="utf-8")
    print("wrote %s (%d slugs)" % (OUT.name, len(_slugs())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
