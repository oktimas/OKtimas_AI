# -*- coding: utf-8 -*-
"""Fast list-164 clone coverage counter across local mirrors (no OneDrive walk).

    python scripts/list164_clone_status.py [--write-missing repo_sync/targets/x.txt]

Checks only `os.path.isdir` for `<owner>__<repo>`, `_meta`, `_lp` variants under
each root, which is fast compared to PowerShell shell enumeration on Windows.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIST = ROOT / "docs" / "empire_user_list_164.txt"
ROOTS = [r"E:\OKTIMAS_REPOS", r"D:\OKTIMAS_REPOS"]  # F: offline/slow 2026-12-20


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write-missing", default="")
    ap.add_argument("--json", default="")
    args = ap.parse_args()
    slugs = [ln.strip() for ln in LIST.read_text(encoding="utf-8").splitlines() if ln.strip()]
    have, missing = [], []
    for slug in slugs:
        name = slug.replace("/", "__")
        found = ""
        for root in ROOTS:
            for variant in (name, name + "_meta", name + "_lp"):
                path = Path(root) / variant
                if path.is_dir():
                    found = str(path)
                    break
            if found:
                break
        (have if found else missing).append(slug)
    print("total=%d have=%d missing=%d" % (len(slugs), len(have), len(missing)))
    if args.write_missing:
        out = ROOT / args.write_missing if not Path(args.write_missing).is_absolute() else Path(args.write_missing)
        out.write_text("\n".join(missing) + "\n", encoding="utf-8")
        print("missing list ->", out.relative_to(ROOT) if str(out).startswith(str(ROOT)) else out)
    if args.json:
        out = ROOT / args.json if not Path(args.json).is_absolute() else Path(args.json)
        out.write_text(json.dumps({"have": have, "missing": missing}, indent=1), encoding="utf-8")
    for slug in missing[:12]:
        print("  -", slug)
    if len(missing) > 12:
        print("  ... %d more" % (len(missing) - 12))
    return 0


if __name__ == "__main__":
    sys.exit(main())
