# -*- coding: utf-8 -*-
"""Generate `brain/programme_lesson_1000.py` — slugs only, in list order.

`programme_canon.canonical_slugs()` isse rows programme me append karta hai
(pehle wali lists ke baad), taake kisi purani list ki order na badle.

    python scripts/gen_programme_lesson_1000.py --check
    python scripts/gen_programme_lesson_1000.py
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_1000 as ub  # noqa: E402

OUT = ROOT / "brain" / "programme_lesson_1000.py"

HEADER = '''"""Hassan ki 1000-repo list (2026-12-16) - slugs only, generated.

Source of truth: `brain/data/empire_user_list_1000_2026-12-16.txt`.
`programme_canon.canonical_slugs()` inhe programme me append karta hai (pehle
wali lists ke baad), taake kisi purani list ki order na badle.

Regenerate: python scripts/gen_programme_lesson_1000.py
"""
from __future__ import annotations

LIST_ID = "1000"
COUNT = %d

LESSON_SLUGS = (
'''

FOOTER = '''
)


__all__ = ["LESSON_SLUGS", "COUNT", "LIST_ID"]
'''


def render() -> str:
    rows = ub.repo_rows()
    body = "".join("    %r,\n" % r["slug"] for r in rows)
    return (HEADER % len(rows)) + body + FOOTER


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    text = render()
    current = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
    if current == text:
        print("programme_lesson_1000 up to date (%d slugs)" % len(ub.repo_rows()))
        return 0
    if args.check:
        print("programme_lesson_1000 STALE")
        return 1
    OUT.write_text(text, encoding="utf-8")
    print("wrote %s (%d slugs)" % (OUT.name, len(ub.repo_rows())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
