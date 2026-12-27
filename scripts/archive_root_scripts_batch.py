"""Batch variant (git-grep verified) of the root-script archive.

Archive unreferenced root scripts into `_archive/root_scripts_2026-12-05/`.

Safety model
------------
* Only files that a full `git grep` pass proved are NOT imported by any
  tracked `.py`/`.pyw` and NOT mentioned in any tracked `.md`/`.toml`/`.json`
  are touched (see the reference analysis in the pilot report).
* Only git-tracked files are archived (untracked files may belong to another
  in-flight generation process).
* Every archived file is recorded with sha256 + size in MANIFEST.json and can
  be restored with `python scripts/restore_root_scripts.py --restore-all`.

Usage:
    python scripts/archive_root_scripts_batch.py --dry-run
    python scripts/archive_root_scripts_batch.py --apply
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCHIVE = os.path.join(BASE, "_archive", "root_scripts_2026-12-05")
MANIFEST = os.path.join(ARCHIVE, "MANIFEST.json")

#: Entry points / helpers that stay in the repo root no matter what.
KEEP = {
    "main.py",
    "config.py",
    "run_tests.py",
    "run_tests_once.py",
}


def _sha256(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def tracked_files() -> set[str]:
    proc = subprocess.run(["git", "ls-files", "*.py"], cwd=BASE,
                          capture_output=True, text=True, encoding="utf-8")
    return {line.strip() for line in (proc.stdout or "").splitlines() if line.strip()}


def root_candidates() -> list[str]:
    out = []
    for entry in sorted(os.listdir(BASE)):
        if entry.startswith((".", "_")) or entry in KEEP:
            continue
        path = os.path.join(BASE, entry)
        if os.path.isfile(path) and entry.endswith(".py"):
            out.append(entry)
    return out


def load_reference_report(path: str) -> dict:
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dry-run", action="store_true", help="sirf report (default)")
    parser.add_argument("--apply", action="store_true", help="actually move + manifest")
    parser.add_argument("--refs", required=True,
                        help="root_refs.json from the analysis pass (unreferenced list)")
    args = parser.parse_args(argv)

    refs = load_reference_report(args.refs)
    unreferenced = {name + ".py" if not name.endswith(".py") else name
                    for name in refs.get("unreferenced", [])}
    tracked = tracked_files()
    candidates = [name for name in root_candidates()
                  if name in unreferenced and name in tracked]

    print(f"root .py files        : {len(root_candidates())}")
    print(f"unreferenced (proved) : {len(unreferenced)}")
    print(f"tracked + safe to move: {len(candidates)}")
    for name in candidates:
        print(f"   {name}")

    if not args.apply:
        print("\nDRY RUN - kuch move nahi hua. `--apply` se lagao.")
        return 0

    os.makedirs(ARCHIVE, exist_ok=True)
    manifest = {"archived_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                "reason": "unreferenced root script (git grep: no imports, no doc mentions)",
                "files": []}
    for name in candidates:
        src = os.path.join(BASE, name)
        dst = os.path.join(ARCHIVE, name)
        entry = {"name": name, "bytes": os.path.getsize(src), "sha256": _sha256(src)}
        shutil.move(src, dst)
        entry["restored_to"] = name
        manifest["files"].append(entry)
        print(f"archived {name}")

    with open(MANIFEST, "w", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=2)
    print(f"\nmanifest: {os.path.relpath(MANIFEST, BASE)} ({len(manifest['files'])} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
