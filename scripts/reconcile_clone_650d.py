#!/usr/bin/env python3
"""Reconcile the 650d clone ledger with the folders that actually exist.

Other sessions move clone roots around (e.g. `C:\\OKTIMAS_REPOS_650D` became
`C:\\OKTIMAS_REPOS_650M` during a cleanup).  The ledger must not claim a path
that is gone, and a repo that exists under a new root must be recorded there.

This script:
1. reads `repo_sync/state/clone_650d.json`;
2. for every entry whose recorded dir is missing, scans the known roots for
   `<owner>__<repo>`;
3. rewrites `dir` / `root` / `status` from what is really on disk;
4. reports per-root totals and any slug with no clone anywhere.

    python scripts/reconcile_clone_650d.py --dry-run
    python scripts/reconcile_clone_650d.py
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650d as ub  # noqa: E402

STATE = ROOT / "repo_sync" / "state" / "clone_650d.json"
ROOTS = (
    Path(r"C:\OKTIMAS_REPOS_650D"),
    Path(r"C:\OKTIMAS_REPOS_650D_META"),
    Path(r"C:\OKTIMAS_REPOS_650M"),
    Path(r"D:\OKTIMAS_REPOS"),
    Path(r"D:\OKTIMAS_REPOS_650D"),
    Path(r"D:\OKTIMAS_REPOS_650D_SRC"),
    Path(r"F:\OKTIMAS_REPOS_650D"),
    Path(r"F:\OKTIMAS_REPOS_650D_META"),
    Path(r"F:\OKTIMAS_REPOS_650D_SRC"),
)


def _slug_dirs() -> dict:
    """slug -> (dir_path, root) for every `<owner>__<repo>` folder on disk."""
    out: dict = {}
    for root in ROOTS:
        if not root.exists():
            continue
        try:
            with _scandir(root) as it:
                for entry in it:
                    if not entry.is_dir(follow_symlinks=False):
                        continue
                    slug = entry.name.replace("__", "/", 1).lower()
                    # prefer a real working tree over a bare metadata clone
                    keep = out.get(slug)
                    is_src = (Path(entry.path) / ".git").exists()
                    if keep is None or (is_src and not keep[2]):
                        out[slug] = (entry.path, str(root), is_src)
        except Exception:
            continue
    return out


def _scandir(path: Path):
    import os
    return os.scandir(str(path))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}
    repos = state.setdefault("repos", {})
    on_disk = _slug_dirs()

    fixed = missing = 0
    for slug, rec in repos.items():
        d = rec.get("dir")
        if d and Path(d).exists():
            continue
        hit = on_disk.get(slug.lower())
        if hit:
            rec["dir"], rec["root"], rec["restored_from_scan"] = hit[0], hit[1], True
            rec["status"] = "already-cloned"
            rec["phase"] = "source" if hit[2] else "metadata"
            fixed += 1
        else:
            # the recorded folder is gone (another session purged the drive) —
            # say so instead of pretending the clone still exists
            rec["last_dir"] = rec.pop("dir", "")
            rec["status"] = "purged-missing"
            rec["purged_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
            missing += 1

    for row in ub.repo_rows():
        slug = row["slug"]
        if slug.lower() in repos:
            continue
        hit = on_disk.get(slug.lower())
        if hit:
            repos[slug] = {"status": "already-cloned", "phase": "source" if hit[2] else "metadata",
                           "dir": hit[0], "root": hit[1], "user_num": row["num"],
                           "size_kb": row["size_kb"], "restored_from_scan": True}

    roots: dict = {}
    for rec in repos.values():
        roots[rec.get("root") or "?"] = roots.get(rec.get("root") or "?", 0) + 1

    print(f"ledger entries: {len(repos)} | paths fixed: {fixed} | still missing: {missing}")
    for r, n in sorted(roots.items(), key=lambda kv: -kv[1]):
        print(f"  {n:4d}  {r}")
    print(f"unique 650d slugs: {len({r['slug'].lower() for r in ub.repo_rows()})}"
          f" | covered by a recorded clone: {len(repos)}")
    state["reconciled_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    if args.dry_run:
        print("dry-run: nothing written")
        return 0
    STATE.write_text(json.dumps(state, indent=1), encoding="utf-8")
    print("wrote", STATE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
