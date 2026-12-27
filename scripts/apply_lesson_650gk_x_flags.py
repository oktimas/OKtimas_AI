#!/usr/bin/env python3
"""Finalise batch 650gk: mark the rows with no upstream repo as `x`.

The list fixture is append-only in spirit: row numbers and order are immutable,
and `x` was already the declared flag for "no open-source GitHub repo to
integrate".  This script only rewrites the *flag column* of rows whose verified
resolution is `none`; slugs, numbering and every `q` flag stay exactly as the
user wrote them.

Run: python scripts/apply_lesson_650gk_x_flags.py [--dry-run]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "brain" / "data"
BATCH = "650gk"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    list_file = DATA / f"empire_user_list_{BATCH}.txt"
    aliases = json.loads((DATA / f"empire_batch_{BATCH}_aliases.json").read_text(encoding="utf-8"))["rows"]
    no_upstream = {k for k, v in aliases.items() if v.get("how") == "none"}
    lines = list_file.read_text(encoding="utf-8").splitlines()
    changed = 0
    out = []
    for line in lines:
        if not line.strip() or line.startswith("#"):
            out.append(line)
            continue
        parts = line.split("|")
        if len(parts) >= 3 and parts[0].strip().isdigit():
            num = parts[0].strip()
            flag = parts[2].strip()
            if num in no_upstream and "x" not in flag:
                flag = (flag + "x").strip()
                parts[2] = flag
                changed += 1
            line = "|".join(parts)
        out.append(line)
    print(f"rows with no upstream: {len(no_upstream)} | flag updated: {changed}")
    if args.dry_run:
        print("dry-run: nothing written")
        return 0
    list_file.write_text("\n".join(out) + "\n", encoding="utf-8")

    # keep a status sidecar honest
    st_path = DATA / f"empire_batch_{BATCH}_status.json"
    if st_path.exists():
        st = json.loads(st_path.read_text(encoding="utf-8"))
        st["x_flagged"] = len(no_upstream)
        st_path.write_text(json.dumps(st, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {list_file.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
