#!/usr/bin/env python3
"""Reconcile snapshot state against what actually exists on the drives.

CloudStore X mounts remount under rotating letters and sometimes flap. A state
entry can say `ok` while its file is unreachable. This script lists every live
drive's OKTIMAS_SNAPSHOTS folder (thread-timeout safe), and for each `ok` entry:

  * file found on any live drive  -> keep ok (fix `path` if the letter moved)
  * file not found anywhere       -> status = `missing` (worker re-downloads it)

It writes the corrected states back to every `snapshots*.json` that has the key.
Use --dry-run first.

    python scripts/repo_sync_snapshots_reconcile.py --dry-run
    python scripts/repo_sync_snapshots_reconcile.py
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE_DIR = ROOT / "repo_sync" / "state"
SUBDIR = "OKTIMAS_SNAPSHOTS"
SUBDIRS_SEARCH = ("OKTIMAS_SNAPSHOTS", "OKTIMAS_TARBALLS")


def list_snapshots(drive: str) -> list[tuple[str, str]] | None:
    """Return [(filename, fullpath)] across known snapshot dirs on a drive, or
    None on timeout/error."""
    result: dict[str, object] = {}

    def work():
        out = []
        try:
            for sub in SUBDIRS_SEARCH:
                d = os.path.join(drive + ":\\", sub)
                if os.path.isdir(d):
                    for f in os.listdir(d):
                        if f.endswith(".tar.gz"):
                            out.append((f, os.path.join(d, f)))
            result["files"] = out
        except OSError as exc:
            result["err"] = str(exc)

    th = threading.Thread(target=work, daemon=True)
    th.start()
    th.join(10)
    if th.is_alive():
        return None
    return result.get("files") if "files" in result else []


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    live: dict[str, str] = {}        # filename lower -> full path
    for letter in "TEFGHIJKLMNOPQRSTUVWXYZ":
        root = f"{letter}:\\"
        if not os.path.exists(root):
            continue
        files = list_snapshots(letter)
        if files is None:
            print(f"[reconcile] {letter}: unresponsive, skipped")
            continue
        for f, full in files:
            live[f.lower()] = full
        print(f"[reconcile] {letter}: {len(files)} files")

    state_paths = sorted(STATE_DIR.glob("snapshots*.json"))
    fixed = missing = unchanged = 0
    for sp in state_paths:
        try:
            data = json.loads(sp.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        repos = data.get("repos") or {}
        changed = False
        for key, v in repos.items():
            if v.get("status") != "ok":
                continue
            name = key.replace("/", "__") + ".tar.gz"
            found = live.get(name.lower())
            if found:
                if v.get("path") != found:
                    v["path"] = found
                    fixed += 1
                    changed = True
                else:
                    unchanged += 1
            else:
                v["status"] = "missing"
                v["note"] = "file not found on any live drive at reconcile"
                missing += 1
                changed = True
        if changed and not args.dry_run:
            tmp = sp.with_suffix(sp.suffix + ".tmp")
            tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
            tmp.replace(sp)
    print(f"[reconcile] unchanged={unchanged} path_fixed={fixed} marked_missing={missing} "
          f"(dry_run={args.dry_run})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
