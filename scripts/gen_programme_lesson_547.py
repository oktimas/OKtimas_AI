"""Generate `brain/programme_lesson_547.py` from the exact 547-repo list file.

The list file is the authority; this generator turns it into the immutable code
tuple that `brain.programme_canon.canonical_slugs()` appends.  Regenerating is
idempotent (same input -> byte-identical output).

    python scripts/gen_programme_lesson_547.py           # write
    python scripts/gen_programme_lesson_547.py --check   # 0 = fresh
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_547.txt"
OUT_FILE = ROOT / "brain" / "programme_lesson_547.py"

HEADER = '''"""User list #547 — Hassan's fourth repo batch (2026-12-06), generated.

Source of truth: `brain/data/empire_user_list_547.txt` (exact order, never
renumbered).  Regenerate with `python scripts/gen_programme_lesson_547.py`.

`brain.programme_canon.canonical_slugs()` appends these after the 550 anchor and
the approved extensions, deduping case-insensitively — so a repo that was
already requested keeps its original position and is never integrated twice.

Slugs: {count}
SHA-256 of the joined list: {sha}
"""
from __future__ import annotations

LIST_ID = "547"
COUNT = {count}
SHA256 = "{sha}"

LESSON_SLUGS: tuple[str, ...] = (
{body}
)
'''


def _slugs() -> list[str]:
    slugs = []
    for line in LIST_FILE.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("|")
        if len(parts) >= 2 and "/" in parts[1]:
            slugs.append(parts[1].strip())
    return slugs


def render() -> str:
    slugs = _slugs()
    sha = hashlib.sha256("\n".join(slugs).encode("utf-8")).hexdigest()
    body = "\n".join('    "%s",' % s for s in slugs)
    return HEADER.format(count=len(slugs), sha=sha, body=body)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    text = render()
    if args.check:
        current = OUT_FILE.read_text(encoding="utf-8") if OUT_FILE.exists() else ""
        if current != text:
            print("stale: %s" % OUT_FILE.name)
            return 1
        print("fresh: %s (%d slugs)" % (OUT_FILE.name, len(_slugs())))
        return 0
    OUT_FILE.write_text(text, encoding="utf-8")
    print("wrote %s (%d slugs)" % (OUT_FILE.name, len(_slugs())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
