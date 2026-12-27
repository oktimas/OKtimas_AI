#!/usr/bin/env python3
"""Clone Hassan's ninth list (650d) — two-phase, resumable, disk-honest.

Disk reality measured on this machine (2026-12-10): C: ~2 GB free, D: 0.25 GB,
F: is a USB FAT32 volume whose directory listing itself stalls under load.  The
full shallow set for this list is 124 GB, so "clone everything with source" is
physically impossible — pretending otherwise would be a lie.

So this script does what is possible, in two phases, smallest first:

    phase 1  metadata : `git clone --bare --depth 1 --filter=tree:0`
                        one commit per repo, ~50 KB each, all 480+ repos
                        (~50 MB).  Proves the clone works and keeps the URL,
                        default branch and HEAD sha locally.
    phase 2  source   : `git clone --depth 1 --single-branch` for the smallest
                        repos (<= SOURCE_MAX_KB), ascending, until the free
                        space floor is reached.  Real working trees.

Every repo is recorded in `repo_sync/state/clone_650d.json` with its phase,
size and status, so an interrupted run resumes, and `--verify` re-checks each
recorded clone with `git rev-parse HEAD`.

    python scripts/clone_batch_650d.py --dry-run
    python scripts/clone_batch_650d.py --phase all --workers 4
    python scripts/clone_batch_650d.py --verify
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650d as ub  # noqa: E402

META_DIR = Path(r"C:\OKTIMAS_REPOS_650D")
SRC_DIR = Path(r"C:\OKTIMAS_REPOS_650D_SRC")
STATE = ROOT / "repo_sync" / "state" / "clone_650d.json"
INVENTORY = ROOT / "repo_sync" / "state" / "disk_inventory.json"

SOURCE_MAX_KB = 8 * 1024        # <=8 MB -> real working tree
DISK_FLOOR_GB = 0.8             # leave the system drive usable
LOCK = threading.Lock()


def _free_gb(path: Path) -> float:
    try:
        return shutil.disk_usage(str(path)).free / (1024 ** 3)
    except Exception:
        return 0.0


def _existing() -> dict:
    """slug -> {dir, root} for clones already on this machine (any batch).

    Scans the real roots (the shared inventory goes stale when sessions move or
    purge clone folders); a missing ledger path is not a clone.
    """
    out: dict = {}
    for root in (META_DIR, SRC_DIR, Path(r"C:\OKTIMAS_REPOS_650M"),
                 Path(r"D:\OKTIMAS_REPOS"), Path(r"F:\OKTIMAS_REPOS_650D"),
                 Path(r"F:\OKTIMAS_REPOS_650D_META"),
                 Path(r"F:\OKTIMAS_REPOS_650D_SRC")):
        if not root.exists():
            continue
        try:
            with os.scandir(str(root)) as it:
                for entry in it:
                    if entry.is_dir(follow_symlinks=False):
                        out.setdefault(entry.name.replace("__", "/", 1).lower(),
                                       {"dir": entry.name, "root": str(root)})
        except Exception:
            continue
    return out


def _run(cmd: list[str], timeout: int = 600) -> tuple[int, str]:
    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["GIT_ASKPASS"] = "echo"
    try:
        proc = subprocess.run(cmd, env=env, capture_output=True, text=True,
                              timeout=timeout)
        return proc.returncode, (proc.stderr or proc.stdout or "")[-400:]
    except subprocess.TimeoutExpired:
        return 124, "timeout"
    except Exception as exc:  # noqa: BLE001
        return 1, str(exc)[:200]


def _dest(root: Path, slug: str) -> Path:
    owner, _, repo = slug.partition("/")
    return root / f"{owner}__{repo}"


def clone_meta(slug: str) -> dict:
    dest = _dest(META_DIR, slug)
    if (dest / "HEAD").exists() or (dest / ".git").exists():
        return {"status": "already-cloned", "phase": "metadata", "dir": str(dest)}
    if dest.exists():
        shutil.rmtree(dest, ignore_errors=True)
    code, err = _run(["git", "-c", "credential.helper=", "clone", "--bare",
                      "--depth", "1", "--filter=tree:0", "--no-tags",
                      f"https://github.com/{slug}.git", str(dest)], timeout=300)
    if code != 0:
        shutil.rmtree(dest, ignore_errors=True)
        return {"status": "failed", "phase": "metadata", "code": code, "error": err}
    head, _ = _run(["git", "-C", str(dest), "rev-parse", "HEAD"], timeout=60)
    return {"status": "cloned", "phase": "metadata", "dir": str(dest),
            "head_ok": head == 0}


def clone_src(slug: str) -> dict:
    dest = _dest(SRC_DIR, slug)
    if (dest / ".git").exists():
        return {"status": "already-cloned", "phase": "source", "dir": str(dest)}
    if dest.exists():
        shutil.rmtree(dest, ignore_errors=True)
    code, err = _run(["git", "-c", "credential.helper=", "clone", "--depth", "1",
                      "--single-branch", "--no-tags",
                      f"https://github.com/{slug}.git", str(dest)], timeout=600)
    if code != 0:
        shutil.rmtree(dest, ignore_errors=True)
        return {"status": "failed", "phase": "source", "code": code, "error": err}
    return {"status": "cloned", "phase": "source", "dir": str(dest)}


def main() -> int:
    global META_DIR, SRC_DIR, SOURCE_MAX_KB, DISK_FLOOR_GB
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", choices=("metadata", "source", "all"), default="all")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--meta-dir", default=str(META_DIR))
    ap.add_argument("--src-dir", default=str(SRC_DIR))
    ap.add_argument("--source-max-kb", type=int, default=SOURCE_MAX_KB)
    ap.add_argument("--metadata-min-kb", type=int, default=0,
                    help="metadata phase only clones repos at least this big")
    ap.add_argument("--disk-floor-gb", type=float, default=DISK_FLOOR_GB)
    ap.add_argument("--disk-path", default="C:/",
                    help="volume whose free space is watched")
    args = ap.parse_args()

    META_DIR = Path(args.meta_dir)
    SRC_DIR = Path(args.src_dir)
    SOURCE_MAX_KB = args.source_max_kb
    DISK_FLOOR_GB = args.disk_floor_gb
    disk = Path(args.disk_path)

    rows = {}
    for r in ub.repo_rows():
        rows.setdefault(r["slug"].lower(), r)
    have = _existing()

    if args.verify:
        state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}
        ok = bad = 0
        for slug, rec in (state.get("repos") or {}).items():
            if rec.get("status") not in ("cloned", "already-cloned"):
                continue
            code, _ = _run(["git", "-C", rec["dir"], "rev-parse", "HEAD"], timeout=60)
            if code == 0:
                ok += 1
            else:
                bad += 1
                print("  BAD", slug, rec.get("dir"))
        print(f"verify: {ok} ok, {bad} bad")
        return 0 if bad == 0 else 1

    todo = [r for key, r in sorted(rows.items(), key=lambda kv: kv[1]["size_kb"])
            if key not in have]
    if args.limit:
        todo = todo[: args.limit]
    est = sum(r["size_kb"] for r in todo) / 1024 / 1024
    print(f"resolved slugs: {len(rows)} | already on disk: {len(rows) - len(todo)}"
          f" | to clone: {len(todo)} | full size {est:.1f} GB"
          f" | disk {disk} free {_free_gb(disk):.2f} GB")
    if args.dry_run:
        for r in todo[:10]:
            print("  +", r["slug"], f"{r['size_kb']/1024:.1f} MB")
        print("dry-run: nothing cloned")
        return 0

    state = {"generated_at": "", "meta_dir": str(META_DIR), "src_dir": str(SRC_DIR),
             "repos": {}}
    if STATE.exists():
        try:
            state = json.loads(STATE.read_text(encoding="utf-8"))
            state.setdefault("repos", {})
        except Exception:
            pass

    def record(slug, res, base=None):
        with LOCK:
            prev = state["repos"].get(slug) or {}
            merged = {**prev, **res}
            if base is not None and prev.get("size_kb") is not None:
                merged["size_kb"] = prev["size_kb"]
            state["repos"][slug] = merged
            state["generated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
            if len(state["repos"]) % 10 == 0:
                STATE.write_text(json.dumps(state, indent=1), encoding="utf-8")

    counts: dict = {}

    if args.phase in ("metadata", "all"):
        META_DIR.mkdir(parents=True, exist_ok=True)
        meta_todo = [r for r in todo if r["size_kb"] >= args.metadata_min_kb]
        print(f"[phase 1] metadata clones -> {META_DIR} ({len(meta_todo)} repos"
              f" >= {args.metadata_min_kb//1024} MB)")
        def work_meta(row):
            if _free_gb(disk) < DISK_FLOOR_GB:
                return row["slug"], {"status": "skipped-disk-full", "phase": "metadata"}
            res = clone_meta(row["slug"])
            res["size_kb"] = row["size_kb"]
            res["user_num"] = row["num"]
            record(row["slug"], res)
            return row["slug"], res
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            done = 0
            for slug, res in pool.map(work_meta, meta_todo):
                done += 1
                counts[res["status"]] = counts.get(res["status"], 0) + 1
                if done % 25 == 0:
                    print(f"  meta {done}/{len(meta_todo)} {counts}")

    if args.phase in ("source", "all"):
        SRC_DIR.mkdir(parents=True, exist_ok=True)
        # the source tier is independent of the metadata tier: a repo may have a
        # bare metadata clone and still need a real working tree here
        small = []
        for row in sorted(rows.values(), key=lambda r: r["size_kb"]):
            if row["size_kb"] > SOURCE_MAX_KB:
                continue
            if _dest(SRC_DIR, row["slug"]).joinpath(".git").exists():
                continue
            small.append(row)
        print(f"[phase 2] source clones (<= {SOURCE_MAX_KB//1024} MB): {len(small)} repos")
        def work_src(row):
            if _free_gb(disk) < DISK_FLOOR_GB:
                return row["slug"], {"status": "skipped-disk-full", "phase": "source"}
            res = clone_src(row["slug"])
            res["size_kb"] = row["size_kb"]
            res["user_num"] = row["num"]
            record(row["slug"], res)
            return row["slug"], res
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            done = 0
            for slug, res in pool.map(work_src, small):
                done += 1
                counts[res["status"]] = counts.get(res["status"], 0) + 1
                if done % 25 == 0:
                    print(f"  src {done}/{len(small)} {counts}"
                          f" free={_free_gb(disk):.2f}GB")

    state["generated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    STATE.write_text(json.dumps(state, indent=1), encoding="utf-8")
    print("summary:", counts)
    print("state:", STATE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
