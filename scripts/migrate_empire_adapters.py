#!/usr/bin/env python3
"""Move generated empire template adapters out of `brain/` into `_archive/`.

Same-volume `os.replace` is a rename: it does not read or rewrite the files, so
it is fast even on OneDrive.  The files are NOT deleted — they live in
`_archive/empire_adapters_2026-12-19/` and can be moved back with
`--restore` (or manually).  Only files classified as `template` by
`scripts/audit_adapter_templates.py` AND whose ident maps to a manifest spec
are moved; hand-written / orphan files stay in `brain/`.

    python scripts/migrate_empire_adapters.py --dry-run
    python scripts/migrate_empire_adapters.py --apply --owner hassan
    python scripts/migrate_empire_adapters.py --restore
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

BRAIN = ROOT / "brain"
ARCHIVE_DIR = ROOT / "_archive" / "empire_adapters_2026-12-19"
SCAN_FILE = ROOT / "docs" / "ADAPTER_TEMPLATES.json"
MANIFEST_PATH = ROOT / "docs" / "ADAPTER_FACTORY_MIGRATION.json"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--restore", action="store_true")
    ap.add_argument("--owner", default="hassan")
    ap.add_argument("--scan", default=str(SCAN_FILE))
    args = ap.parse_args()

    if args.restore:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        moved = 0
        for row in manifest.get("files", []):
            src = ARCHIVE_DIR / row["file"]
            dst = BRAIN / row["file"]
            if src.exists():
                os.replace(src, dst)
                moved += 1
        print("restored %d adapter files" % moved)
        return 0

    scan = json.loads(Path(args.scan).read_text(encoding="utf-8"))
    rows = scan.get("rows", [])
    templates = [r for r in rows if r.get("kind") == "template"]
    from brain import empire_factory as ef
    import importlib
    empire_repos = importlib.import_module("brain.empire_repos")
    mapping = ef.build_spec_map()
    current = set(os.listdir(BRAIN))

    to_move = []
    orphans = []
    for row in templates:
        name = row["file"]
        if name not in current:
            continue
        ident = row.get("ident", "")
        if ident not in mapping:
            orphans.append(name)
            continue
        to_move.append({"file": name, "ident": ident})
    print("templates=%d to_move=%d orphan_kept=%d" % (len(templates), len(to_move), len(orphans)))
    if orphans:
        print("  orphans sample:", orphans[:8])
    if not args.apply or args.dry_run:
        print("dry-run: nothing moved")
        return 0

    from brain import platform_locks as pl
    claim = pl.claim("migrate-empire-adapters", args.owner, ttl_hours=2,
                     note="adapter factory migration")
    if not claim.get("ok"):
        print("claim failed:", claim)
        return 1

    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
    moved_rows = []
    failed = []
    for item in to_move:
        src = BRAIN / item["file"]
        dst = ARCHIVE_DIR / item["file"]
        try:
            os.replace(src, dst)
            moved_rows.append(item)
        except OSError as exc:
            failed.append({"file": item["file"], "error": str(exc)[:120]})
    manifest = {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "archive_dir": str(ARCHIVE_DIR),
        "note": "moved by os.replace; original paths are brain/<file>; restore with --restore",
        "moved": len(moved_rows),
        "failed": len(failed),
        "files": moved_rows,
        "orphans_kept": orphans,
        "failed_sample": failed[:20],
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=1, ensure_ascii=False),
                             encoding="utf-8")
    pl.release("migrate-empire-adapters", args.owner)
    print("moved %d adapter files to %s · failed %d" % (len(moved_rows), ARCHIVE_DIR.name, len(failed)))
    print("manifest:", MANIFEST_PATH)
    return 0 if not failed else 3


if __name__ == "__main__":
    raise SystemExit(main())
