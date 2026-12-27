"""Restore root scripts archived by `scripts/archive_root_scripts.py`.

Usage:
    python scripts/restore_root_scripts.py --list
    python scripts/restore_root_scripts.py --check
    python scripts/restore_root_scripts.py --restore MAPIE_integration.py
    python scripts/restore_root_scripts.py --restore-all

Safety: every restore verifies the sha256 from MANIFEST.json before copying
back to the repo root, and refuses to overwrite an existing file.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCHIVE = os.path.join(BASE, "_archive", "root_scripts_2026-12-05")
MANIFEST = os.path.join(ARCHIVE, "MANIFEST.json")


def sha256(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_manifest() -> dict:
    if not os.path.isfile(MANIFEST):
        raise SystemExit(f"manifest not found: {MANIFEST}\n"
                         f"(root scripts archived hain? scripts/archive_root_scripts.py dekho)")
    with open(MANIFEST, encoding="utf-8") as handle:
        return json.load(handle)


def cmd_list(manifest: dict) -> int:
    print(f"archive: {os.path.relpath(ARCHIVE, BASE)}  ({manifest['archived_at']})")
    for entry in manifest["files"]:
        marker = "ok " if os.path.isfile(os.path.join(ARCHIVE, entry["name"])) else "MISSING"
        print(f"  [{marker}] {entry['name']:45s} {entry['bytes']:>7} bytes")
    return 0


def cmd_check(manifest: dict) -> int:
    bad = 0
    for entry in manifest["files"]:
        path = os.path.join(ARCHIVE, entry["name"])
        if not os.path.isfile(path):
            print(f"  MISSING {entry['name']}")
            bad += 1
            continue
        if sha256(path) != entry["sha256"]:
            print(f"  CORRUPT {entry['name']} (sha256 mismatch)")
            bad += 1
    print(f"checked {len(manifest['files'])} archived files, {bad} problem(s)")
    return 0 if bad == 0 else 1


def restore_one(entry: dict) -> bool:
    src = os.path.join(ARCHIVE, entry["name"])
    dst = os.path.join(BASE, entry["name"])
    if not os.path.isfile(src):
        print(f"  skip {entry['name']}: archive copy missing")
        return False
    if os.path.exists(dst):
        print(f"  skip {entry['name']}: root file already exists")
        return False
    if sha256(src) != entry["sha256"]:
        print(f"  refuse {entry['name']}: sha256 mismatch")
        return False
    shutil.copy2(src, dst)
    print(f"  restored {entry['name']}")
    return True


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--list", action="store_true", help="manifest dikhao")
    group.add_argument("--check", action="store_true", help="archived copies + sha256 verify")
    group.add_argument("--restore", nargs="+", metavar="NAME", help="specific file(s) wapas lao")
    group.add_argument("--restore-all", action="store_true", help="saare wapas lao")
    args = parser.parse_args(argv)

    manifest = load_manifest()
    if args.check:
        return cmd_check(manifest)
    if args.restore or args.restore_all:
        if args.restore_all:
            entries = manifest["files"]
        else:
            wanted = {name if name.endswith(".py") else name + ".py" for name in args.restore}
            by_name = {entry["name"]: entry for entry in manifest["files"]}
            entries = [by_name[name] for name in wanted if name in by_name]
            unknown = wanted - set(by_name)
            for name in sorted(unknown):
                print(f"  unknown: {name}")
        restored = sum(1 for entry in entries if restore_one(entry))
        print(f"restored {restored}/{len(entries)}")
        return 0 if restored == len(entries) else 1
    return cmd_list(manifest)


if __name__ == "__main__":
    sys.exit(main())
