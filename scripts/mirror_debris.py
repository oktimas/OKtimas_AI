#!/usr/bin/env python3
"""Find and (optionally) remove mirror debris.

A directory in the mirror can be one of:
  usable    - valid git HEAD and at least one working-tree file
  partial   - valid git HEAD but empty working tree, or no .git but files present
  debris    - .git present, HEAD unreadable, and ZERO working-tree files

Debris is what a clone killed by full disk leaves behind: git objects with no
HEAD and no code. It is not a repository in any useful sense and re-cloning it
later needs the space it is holding. Only `debris` is ever removed, and only
with --delete.

Usage:
    python scripts/mirror_debris.py                 # report only
    python scripts/mirror_debris.py --delete        # remove debris dirs
    python scripts/mirror_debris.py --delete --min-mb 50
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys

DEFAULT_DEST = r"D:\OKTIMAS_REPOS"


def git_head(path: str) -> str:
    try:
        p = subprocess.run(
            ["git", "-c", "core.protectNTFS=false", "rev-parse", "--short", "HEAD"],
            cwd=path, capture_output=True, text=True, timeout=20,
            stdin=subprocess.DEVNULL,
        )
        return (p.stdout or "").strip() if p.returncode == 0 else ""
    except (subprocess.TimeoutExpired, OSError):
        return ""


def work_file_count(path: str, cap: int = 50) -> int:
    n = 0
    for root, dirs, files in os.walk(path):
        dirs[:] = [d for d in dirs if d != ".git"]
        n += len(files)
        if n >= cap:
            return cap
    return n


def dir_bytes(path: str) -> int:
    total = 0
    for root, _dirs, files in os.walk(path):
        for f in files:
            try:
                total += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
    return total


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dest", default=DEFAULT_DEST)
    ap.add_argument("--delete", action="store_true")
    ap.add_argument("--min-mb", type=float, default=0.0,
                    help="only consider debris at least this large")
    ap.add_argument("--json", default="")
    args = ap.parse_args(argv)

    if not os.path.isdir(args.dest):
        print(f"FAIL: {args.dest} not found")
        return 1

    dirs = sorted(d for d in os.listdir(args.dest)
                  if os.path.isdir(os.path.join(args.dest, d)) and not d.startswith(("_", "$")))

    debris, usable, partial = [], 0, 0
    for i, name in enumerate(dirs, 1):
        path = os.path.join(args.dest, name)
        has_git = os.path.isdir(os.path.join(path, ".git"))
        if has_git and git_head(path):
            files = work_file_count(path)
            if files:
                usable += 1
            else:
                partial += 1
            continue
        if not has_git:
            files = work_file_count(path)
            if files:
                partial += 1
            else:
                debris.append({"name": name, "path": path, "bytes": dir_bytes(path)})
            continue
        # .git present, HEAD unreadable
        files = work_file_count(path)
        if files:
            partial += 1
        else:
            debris.append({"name": name, "path": path, "bytes": dir_bytes(path)})
        if i % 250 == 0:
            print(f"  scanned {i}/{len(dirs)}  usable={usable} partial={partial} debris={len(debris)}",
                  flush=True)

    big = sorted((d for d in debris if d["bytes"] / (1024 ** 2) >= args.min_mb),
                 key=lambda d: -d["bytes"])
    total_mb = sum(d["bytes"] for d in big) / (1024 ** 2)

    print(f"\nscanned : {len(dirs)}")
    print(f"usable  : {usable}")
    print(f"partial : {partial}")
    print(f"debris  : {len(debris)}  ({total_mb:.1f} MB with >= {args.min_mb} MB)")
    for d in big[:20]:
        print(f"   {d['name']:<46} {d['bytes'] / (1024 ** 2):8.1f} MB")

    if args.json:
        json.dump({"debris": big, "usable": usable, "partial": partial},
                  open(args.json, "w", encoding="utf-8"), indent=1)

    if args.delete and big:
        freed = 0
        removed = 0
        for d in big:
            # git pack files are read-only on Windows; rmtree fails with
            # WinError 5 unless the attribute is cleared first.
            for root, dirs, files in os.walk(d["path"]):
                for name in dirs + files:
                    try:
                        os.chmod(os.path.join(root, name), 0o700)
                    except OSError:
                        pass
            try:
                shutil.rmtree(d["path"])
                freed += d["bytes"]
                removed += 1
            except OSError as exc:
                print(f"   could not remove {d['name']}: {exc}")
        print(f"\nremoved {removed} debris directories, freed {freed / (1024 ** 3):.2f} GB")
    elif big:
        print("\n(report only — pass --delete to remove debris)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
