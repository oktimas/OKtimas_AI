#!/usr/bin/env python3
"""Upgrade licence truth for ANY user list from the real LICENSE files on disk.

Generic version of `apply_clone_licenses_920.py`: works for any list module and
any sync roots (D:, F:, G:, ...).  A row becomes `license_verified: true` only
when the clone/snapshot on disk contains a LICENSE/COPYING file whose signature
phrases match a known licence — never by guessing.

    python scripts/apply_licenses_list.py --module brain.user_batch_650f \
        --roots D F G --json repo_sync/state/license_650f.json
"""
from __future__ import annotations

import argparse
import importlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.apply_clone_licenses_920 import classify, read_license  # noqa: E402

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"


def clone_index(drives: list[str]) -> dict[str, Path]:
    idx: dict[str, Path] = {}
    for drive in drives:
        root = Path(f"{drive}:\\OKTIMAS_REPOS")
        if not root.is_dir():
            continue
        try:
            for child in root.iterdir():
                if child.is_dir() and "__" in child.name:
                    idx.setdefault(child.name.lower(), child)
        except OSError:
            continue
    for extra in ("repos", "external", "external_clones"):
        base = ROOT / extra
        if base.is_dir():
            try:
                for child in base.iterdir():
                    if child.is_dir() and "__" in child.name:
                        idx.setdefault(child.name.lower(), child)
            except OSError:
                continue
    return idx


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--module", required=True)
    ap.add_argument("--roots", nargs="*", default=["D", "F", "G"])
    ap.add_argument("--json")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    ub = importlib.import_module(args.module)
    manifest = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    by_slug = {str(r.get("slug", "")).lower(): r for r in manifest if isinstance(r, dict)}
    roots = clone_index(args.roots)

    audit, changed = [], 0
    for row in ub.repo_rows():
        spec = by_slug.get(row["slug"].lower())
        if spec is None:
            continue
        owner, _, repo = row["slug"].partition("/")
        path = roots.get(f"{owner}__{repo}".lower())
        entry = {"num": row["num"], "slug": row["slug"], "clone": str(path) if path else ""}
        if not path:
            entry.update({"clone_status": "missing", "license": "unverified",
                          "license_detail": "no source on disk yet"})
            audit.append(entry)
            continue
        has_git = (path / ".git").exists()
        marker = (path / ".oktimas_source_snapshot.json").exists()
        name, text = read_license(path)
        spdx, reason = classify(text)
        entry.update({
            "clone_status": "git-clone" if has_git else ("snapshot" if marker else "source"),
            "license_file": name,
            "license": spdx or "unverified",
            "license_detail": reason if spdx else f"{name or 'no license file'}: {reason}",
        })
        audit.append(entry)
        if not args.dry_run:
            spec["clone_status"] = entry["clone_status"]
            spec["clone_path"] = entry["clone"]
            spec["link_status"] = "ok"
            if spdx:
                spec["license"] = spdx
                spec["license_verified"] = True
                spec["license_detail"] = entry["license_detail"]
                changed += 1
            elif entry.get("license_detail"):
                spec["license_detail"] = entry["license_detail"]

    verified = sum(1 for a in audit if a.get("license") not in ("", "unverified"))
    present = sum(1 for a in audit if a.get("clone"))
    print(f"{getattr(ub, 'LIST_ID', args.module)}: rows {len(audit)} | source on disk {present} "
          f"| licence verified {verified} | upgraded {changed}")
    if args.json:
        out = Path(args.json)
        if not out.is_absolute():
            out = ROOT / out
        out.write_text(json.dumps(audit, indent=1, ensure_ascii=False), encoding="utf-8")
        print("audit:", out)
    if args.dry_run:
        return 0
    tmp = SPECS_FILE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, SPECS_FILE)
    print("manifest updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
