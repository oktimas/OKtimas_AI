#!/usr/bin/env python3
"""Reconcile the 650c R2R row after the upstream rename.

Situation (measured):
  * 650c list row 89 is `SciPhi-AI/R2R` and its old `url_check` recorded the
    same name (checked 2026-12-10).
  * GitHub now serves that repository as `ehl-markets/R2R` (HTTP 200, verified
    live), and the 650j batch recorded the rename, so the manifest owns exactly
    one row: `ehl-markets/R2R` (list_id 650j).
  * The 650c url_check still pointed at the old name, so the 650c test
    (`every unique slug is in the manifest`) failed.

This script updates the 650c evidence consistently:
  1. `empire_batch_650c_url_check.json` row 89 -> full_name ehl-markets/R2R
  2. `programme_lesson_650c.py` slug list -> ehl-markets/R2R + new SHA-256
  3. remove the stale duplicate module `empire_sciphi_ai_r2r_integration.py`

Run: python scripts/reconcile_650c_r2r.py [--dry-run]
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import re
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "brain" / "data"
BRAIN = ROOT / "brain"
OLD, NEW, ROW = "SciPhi-AI/R2R", "ehl-markets/R2R", "89"


def _write(path: Path, text: str) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    for _ in range(12):
        try:
            tmp.replace(path)
            return
        except OSError:
            time.sleep(1.5)
    path.write_text(text, encoding="utf-8")


def _sha_for_programme(text: str) -> str:
    """Recompute the hash the same way programme_canon/gen scripts do."""
    m = re.search(r"LESSON_SLUGS[^=]*=\s*([\(\[].*?[\)\]])", text, re.S)
    if not m:
        raise SystemExit("LESSON_SLUGS literal not found in programme file")
    node = ast.literal_eval(m.group(1))
    slugs = list(node)
    joined = "\n".join(str(s) for s in slugs)
    return hashlib.sha256(joined.encode()).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    # 1) url_check evidence
    check_file = DATA / "empire_batch_650c_url_check.json"
    check = json.loads(check_file.read_text(encoding="utf-8"))
    row = check["rows"].get(ROW)
    if row:
        print("before:", {k: row.get(k) for k in ("slug", "full_name", "status")})
        row["full_name"] = NEW
        row["renamed_from"] = OLD
        row["renote"] = "rechecked 2026-12-19 against api.github.com: repository moved"
        if not args.dry_run:
            _write(check_file, json.dumps(check, indent=1, ensure_ascii=False))
    else:
        print("WARN: row 89 not in url_check")

    # 2) programme module
    prog_file = BRAIN / "programme_lesson_650c.py"
    prog = prog_file.read_text(encoding="utf-8")
    if OLD in prog:
        prog2 = prog.replace(OLD, NEW)
        sha = _sha_for_programme(prog2)
        prog2 = re.sub(r'SHA256\s*=\s*"[0-9a-f]{64}"', f'SHA256 = "{sha}"', prog2)
        prog2 = re.sub(r"SHA-256 of the joined list: [0-9a-f]{64}",
                       f"SHA-256 of the joined list: {sha}", prog2)
        print("programme: replaced slug, new sha", sha[:12])
        if not args.dry_run:
            _write(prog_file, prog2)
    else:
        print("programme: slug not present (already fixed?)")

    # 3) stale duplicate module
    stale = BRAIN / "empire_sciphi_ai_r2r_integration.py"
    if stale.exists():
        print("removing stale duplicate module:", stale.name)
        if not args.dry_run:
            stale.unlink()
    else:
        print("stale module already gone")

    if args.dry_run:
        print("dry-run: nothing written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
