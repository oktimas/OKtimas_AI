"""Enforce the user's requested programme (550 anchor + approved extensions).

Other sessions keep appending repos to `brain/data/empire_specs.json`; only the
slugs in `brain/programme_canon_550.py` + `brain/programme_extensions.py` are
requested.  This script:

1. keeps the canonical rows (anchor order first, then approved extensions),
2. parks every extra row in `empire_extra_parked.json` (never deleted),
3. removes `brain/empire_<slug>_integration.py` modules for parked rows,
4. refreshes `empire_specs.bak.json`.

Run: python scripts/enforce_canonical_550.py [--dry-run]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import programme_canon as canon  # noqa: E402

SPECS = ROOT / "brain" / "data" / "empire_specs.json"
BAK = ROOT / "brain" / "data" / "empire_specs.bak.json"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--prune-modules", action="store_true",
                    help="also delete empire_*_integration.py of parked rows")
    args = ap.parse_args()
    raw = SPECS.read_text(encoding="utf-8")
    try:
        rows = json.loads(raw)
    except Exception as exc:
        print("manifest unreadable (%s) — restoring from backup" % exc)
        rows = json.loads(BAK.read_text(encoding="utf-8"))
    keep, extra = canon.split_rows(rows)
    for i, row in enumerate(keep, 1):
        row["num"] = i
    slugs = canon.canonical_slugs()
    print("canonical=%d kept=%d parked=%d" % (len(slugs), len(keep), len(extra)))
    missing = [s for s in slugs if s.lower() not in {r["slug"].lower() for r in keep}]
    print("missing from manifest:", missing[:10], "count:", len(missing))
    if args.dry_run:
        for row in extra:
            print("  would park:", row.get("slug"))
        return 0
    if extra:
        parked = []
        if canon.EXTRA_FILE.exists():
            try:
                parked = json.loads(canon.EXTRA_FILE.read_text(encoding="utf-8")).get("rows", [])
            except Exception:
                parked = []
        known = {str(r.get("slug", "")).lower() for r in parked}
        for row in extra:
            if str(row.get("slug", "")).lower() not in known:
                parked.append(row)
        canon.EXTRA_FILE.write_text(json.dumps(
            {"note": "rows found in the manifest that are NOT in the user's 550-item list; "
                     "parked, not integrated",
             "count": len(parked), "rows": parked}, indent=1, ensure_ascii=False),
            encoding="utf-8")
        removed = 0
        if args.prune_modules:
            # opt-in: other sessions may own their own empire_* modules
            keep_mods = {"empire_%s_integration.py" % canon.module_name(r["slug"]) for r in keep}
            for path in (ROOT / "brain").glob("empire_*_integration.py"):
                if path.name not in keep_mods:
                    path.unlink()
                    removed += 1
        print("parked rows:", len(extra), "| removed modules:", removed,
              "(pass --prune-modules to delete non-canonical modules)")
    tmp = SPECS.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(keep, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, SPECS)
    try:
        BAK.write_text(json.dumps(keep, indent=1, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass
    print("manifest rows now:", len(keep))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
