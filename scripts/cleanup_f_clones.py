"""Inventory F:\\OKTIMAS_REPOS and remove only OUR failed/partial clones.

Rules: a directory is removed only when
  * it has no `.oktimas_clone_ok` and no `.oktimas_source_snapshot.json` marker
  * AND it has no `.git` directory (a failed/aborted clone leaves a bare shell)
This never touches a completed clone/snapshot.  Dry-run by default.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(r"F:\OKTIMAS_REPOS")
DRY = "--apply" not in sys.argv


def main() -> int:
    if not ROOT.is_dir():
        print("F:\\OKTIMAS_REPOS missing")
        return 0
    dirs = [d for d in ROOT.iterdir() if d.is_dir()]
    print(f"dirs on F: {len(dirs)}")
    junk, keep, total_mb = [], 0, 0.0
    for d in dirs:
        has_marker = (d / ".oktimas_clone_ok").exists() or (d / ".oktimas_source_snapshot.json").exists()
        has_git = (d / ".git").is_dir()
        size = sum(f.stat().st_size for f in d.rglob("*") if f.is_file())
        if not has_marker and not has_git:
            junk.append((d, size / 1e6))
            total_mb += size / 1e6
        else:
            keep += 1
    print(f"keep (marker or .git): {keep} | junk candidates: {len(junk)} | "
          f"reclaimable: {total_mb:.1f} MB")
    for d, mb in junk[:20]:
        print(f"  {'WOULD REMOVE' if DRY else 'removing'} {d.name} ({mb:.1f} MB)")
    if DRY:
        print("dry-run only — rerun with --apply to remove the candidates")
        return 0
    for d, _mb in junk:
        shutil.rmtree(d, ignore_errors=True)
    print(f"removed {len(junk)} partial dirs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
