# -*- coding: utf-8 -*-
"""Generate `brain/programme_lesson_164.py` from docs/empire_user_list_164.txt.

The canonical tuple must be byte-for-byte reproducible from the user's list:
exact order, no renumbering, SHA-256 of the joined slugs recorded in the module
and checked by tests/test_empire_batch_164.py.

    python scripts/gen_programme_lesson_164.py [--check]
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIST = ROOT / "docs" / "empire_user_list_164.txt"
OUT = ROOT / "brain" / "programme_lesson_164.py"
LIST_ID = "164"

HEADER = '''"""User list #164 — Hassan's twelfth repo batch (2026-12-16), generated.

Source: `docs/empire_user_list_164.txt` (exact order, never renumbered).
Regenerate with `python scripts/gen_programme_lesson_164.py`.

Slugs: {count}
SHA-256 of the joined list: {sha}
"""
from __future__ import annotations

LIST_ID = "{list_id}"
COUNT = {count}
SHA256 = "{sha}"

LESSON_SLUGS: tuple[str, ...] = (
{rows}
)
'''


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    slugs = [ln.strip() for ln in LIST.read_text(encoding="utf-8").splitlines()
             if ln.strip() and not ln.strip().startswith("#")]
    if len(set(s.lower() for s in slugs)) != len(slugs):
        print("ERROR: duplicate slugs in %s" % LIST.name)
        return 2
    sha = hashlib.sha256("\n".join(slugs).encode("utf-8")).hexdigest()
    rows = "\n".join("    %r," % s for s in slugs)
    text = HEADER.format(count=len(slugs), sha=sha, list_id=LIST_ID, rows=rows)
    current = OUT.read_text(encoding="utf-8") if OUT.is_file() else ""
    if current == text:
        print("up to date: %s (%d slugs, sha %s…)" % (OUT.name, len(slugs), sha[:12]))
        return 0
    if args.check:
        print("STALE: %s" % OUT.name)
        return 1
    OUT.write_text(text, encoding="utf-8")
    print("written: %s (%d slugs, sha %s…)" % (OUT.name, len(slugs), sha[:12]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
