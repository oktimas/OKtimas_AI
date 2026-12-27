"""Apply the 650b URL-resolution evidence to the list file (auditable rewrite).

Reads `brain/data/empire_lesson_650b_resolution.json` and rewrites every data line
of `brain/data/empire_user_list_650b.txt`:

  verified -> keep slug, flag cleared
  mapped   -> resolved parent repo, flag cleared
  missing  -> `-|x` (no public GitHub repo to integrate)
  duplicate resolved slug already used by an earlier row -> `-|x` (documented
              duplicate; the first row owns the integration)

Comment lines and numbering are preserved.  A backup of the previous file is
written next to it.

    python scripts/apply_lesson_650b_resolution.py --dry-run
    python scripts/apply_lesson_650b_resolution.py
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

LIST = ROOT / "brain" / "data" / "empire_user_list_650b.txt"
RES = ROOT / "brain" / "data" / "empire_lesson_650b_resolution.json"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    try:
        rows = json.loads(RES.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        print("resolution file unreadable: %s" % exc)
        return 2
    by_given = {str(r.get("given", "")).lower(): r for r in rows if isinstance(r, dict)}
    if len(by_given) < 650:
        print("WARNING: only %d/650 rows resolved — running with what exists" % len(by_given))

    lines = LIST.read_text(encoding="utf-8").splitlines()
    used: dict = {}
    stats = {"verified": 0, "mapped": 0, "missing": 0, "duplicate": 0, "unresolved": 0}
    for i, line in enumerate(lines):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        m = re.match(r"^(\d+)\|([^|]+)(\|[a-z]*)?$", stripped)
        if not m:
            continue
        num = int(m.group(1))
        given = m.group(2)
        if given == "-":
            continue
        rec = by_given.get(given.lower())
        if not rec:
            stats["unresolved"] += 1
            continue
        status = rec.get("status")
        resolved = str(rec.get("resolved") or "")
        if status in ("verified", "mapped") and resolved:
            key = resolved.lower()
            if key in used:
                lines[i] = "%d|-|x" % num
                stats["duplicate"] += 1
                continue
            used[key] = num
            lines[i] = "%d|%s" % (num, resolved)
            stats[status] += 1
        elif status == "missing":
            lines[i] = "%d|-|x" % num
            stats["missing"] += 1
        else:
            stats["unresolved"] += 1

    print(json.dumps(stats))
    if args.dry_run:
        return 0
    bak = LIST.with_suffix(".txt.bak")
    bak.write_text("\n".join(LIST.read_text(encoding="utf-8").splitlines()) + "\n", encoding="utf-8")
    tmp = LIST.with_suffix(".tmp")
    tmp.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.replace(tmp, LIST)
    print("wrote %s (backup %s)" % (LIST.name, bak.name))
    return 0


if __name__ == "__main__":
    sys.exit(main())
