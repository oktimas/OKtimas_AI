"""Generate `brain/programme_lesson_500d19.py` — canonical slice of the 650 list.

    python scripts/gen_programme_lesson_500d19.py [--check]
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_500d19 as ub  # noqa: E402

OUT = ROOT / "brain" / "programme_lesson_500d19.py"


def slugs() -> list:
    seen, out = set(), []
    for row in ub.repo_rows():
        if row["slug_lower"] in seen:
            continue
        seen.add(row["slug_lower"])
        out.append(row["slug"])
    return out


def render() -> str:
    rows = slugs()
    digest = hashlib.sha256("\n".join(r.lower() for r in rows).encode("utf-8")).hexdigest()
    lines = [
        '"""User list #500d19 — Hassan\'s sixth repo batch (2026-12-10), generated.',
        "",
        "Source: `brain/data/empire_user_list_500d19.txt` (exact order, never",
        "renumbered).  Regenerate with `python scripts/gen_programme_lesson_500d19.py`.",
        "",
        "Slugs: %d" % len(rows),
        "SHA-256 of the joined list: %s" % digest,
        '"""',
        "from __future__ import annotations",
        "",
        'LIST_ID = "500d19"',
        "COUNT = %d" % len(rows),
        'SHA256 = "%s"' % digest,
        "",
        "LESSON_SLUGS: tuple[str, ...] = (",
    ]
    lines += ["    %r," % s for s in rows]
    lines += [")", "", "__all__ = [\"LESSON_SLUGS\", \"COUNT\", \"SHA256\", \"LIST_ID\"]", ""]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    text = render()
    current = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
    if current == text:
        print("programme-500d19 up to date (%d slugs)" % len(slugs()))
        return 0
    if args.check:
        print("programme-500d19 STALE")
        return 1
    OUT.write_text(text, encoding="utf-8")
    print("wrote %s (%d slugs)" % (OUT.name, len(slugs())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
