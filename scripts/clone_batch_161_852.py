"""Clone batch #161-#852 (692 repos) to D:\\OKTIMAS_REPOS — disk-safe, resumable.

Reality check (measured 2026-12-06): the 692 repos report ~203 GB on GitHub while
D: has only ~15 GB free.  A full clone is impossible, so this script uses git's
partial-clone filter (`--filter=blob:limit=N`) which checks out the repo normally
but skips blobs above the limit (datasets, checkpoints, media).  All source code
is fetched, so every repo stays readable for integration work.

Features
  * resumable: an existing `.git` directory is left alone
  * disk guard: stops cleanly when the target drive drops below --min-free-gb
  * per-repo timeout + whole-process-tree kill (no orphan git holding a pipe)
  * reads brain/data/empire_batch_161_852_audit.json for the measured size so
    the plan can be sorted smallest-first (maximum coverage per GB)
  * writes D:\\OKTIMAS_REPOS\\batch_161_852_clone_manifest.json

Usage
    python scripts/clone_batch_161_852.py --dry-run
    python scripts/clone_batch_161_852.py --limit 50 --blob-limit 1m
    python scripts/clone_batch_161_852.py --report
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

AUDIT_FILE = ROOT / "brain" / "data" / "empire_batch_161_852_audit.json"
DEFAULT_DEST = Path(os.environ.get("OKTIMAS_REPO_ROOT", r"D:\OKTIMAS_REPOS"))
MANIFEST = "batch_161_852_clone_manifest.json"


def dir_name(slug: str) -> str:
    safe = slug.replace("/", "__")
    return re.sub(r"[^A-Za-z0-9._-]", "_", safe)[:120]


def is_cloned(path: Path) -> bool:
    return (path / ".git").is_dir()


def tree_bytes(path: Path) -> int:
    total = 0
    for item in path.rglob("*"):
        try:
            if item.is_file():
                total += item.stat().st_size
        except OSError:
            continue
    return total


def free_gb(path: Path) -> float:
    try:
        import shutil as sh
        usage = sh.disk_usage(str(path.anchor or path))
        return usage.free / (1024 ** 3)
    except Exception:
        return 0.0


def kill_tree(pid: int) -> None:
    try:
        if sys.platform == "win32":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)],
                           capture_output=True, timeout=30)
        else:
            os.killpg(os.getpgid(pid), 9)
    except Exception:
        pass


def clone_one(slug: str, dest_root: Path, timeout: int, blob_limit: str) -> dict:
    target = dest_root / dir_name(slug)
    url = "https://github.com/" + slug + ".git"
    started = time.time()

    if is_cloned(target):
        return {"slug": slug, "status": "present", "bytes": tree_bytes(target), "seconds": 0.0}
    if target.is_dir():
        shutil.rmtree(target, ignore_errors=True)

    env = dict(os.environ)
    env.update({
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_ASKPASS": "echo",
        "GCM_INTERACTIVE": "never",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_LFS_SKIP_SMUDGE": "1",
    })
    cmd = ["git", "-c", "credential.helper=", "-c", "core.askPass=",
           "clone", "--depth", "1", "--single-branch", "--no-tags", "--quiet"]
    if blob_limit:
        cmd.append("--filter=blob:limit=" + blob_limit)
    cmd += [url, str(target)]

    proc = None
    try:
        proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True, env=env)
        try:
            _out, err = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            kill_tree(proc.pid)
            try:
                proc.communicate(timeout=15)
            except subprocess.TimeoutExpired:
                pass
            shutil.rmtree(target, ignore_errors=True)
            return {"slug": slug, "status": "timeout", "error": ">%ds" % timeout,
                    "seconds": round(time.time() - started, 1)}
        seconds = round(time.time() - started, 1)
        if proc.returncode != 0:
            shutil.rmtree(target, ignore_errors=True)
            lines = (err or "").strip().splitlines()
            return {"slug": slug, "status": "failed",
                    "error": (lines[-1] if lines else "git error")[:200], "seconds": seconds}
        return {"slug": slug, "status": "cloned", "bytes": tree_bytes(target), "seconds": seconds}
    except OSError as exc:
        if proc is not None:
            kill_tree(proc.pid)
        shutil.rmtree(target, ignore_errors=True)
        return {"slug": slug, "status": "error", "error": str(exc)[:200],
                "seconds": round(time.time() - started, 1)}


def load_plan() -> list:
    """Measured rows sorted smallest-first so each GB buys the most repos."""
    try:
        rows = json.loads(AUDIT_FILE.read_text(encoding="utf-8"))
    except Exception:
        rows = []
    plan = []
    for row in rows:
        api = row.get("api") or {}
        slug = row.get("slug") or ""
        if not slug or not api.get("ok"):
            continue
        plan.append({"num": row.get("num"), "slug": slug,
                     "size_kb": int(api.get("size_kb") or 0),
                     "license": api.get("license_spdx") or "NONE",
                     "archived": bool(api.get("archived"))})
    plan.sort(key=lambda r: r["size_kb"])
    return plan


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Disk-safe resumable clone for batch #161-#852")
    ap.add_argument("--dest", default=str(DEFAULT_DEST))
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--blob-limit", default="1m",
                    help="skip blobs above this size (default 1m: code only)")
    ap.add_argument("--min-free-gb", type=float, default=3.0)
    ap.add_argument("--max-size-mb", type=int, default=0,
                    help="skip repos whose reported size exceeds this")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--report", action="store_true")
    args = ap.parse_args(argv)

    dest = Path(args.dest)
    plan = load_plan()
    if not plan:
        print("no audit rows — run scripts/audit_batch_161_852.py first")
        return 2

    if args.max_size_mb:
        plan = [r for r in plan if r["size_kb"] <= args.max_size_mb * 1024]

    present = [r for r in plan if is_cloned(dest / dir_name(r["slug"]))]
    todo = [r for r in plan if not is_cloned(dest / dir_name(r["slug"]))]
    if args.limit:
        todo = todo[: args.limit]

    if args.report or args.dry_run:
        print("planned=%d present=%d todo=%d  free=%.2f GB  blob_limit=%s"
              % (len(plan), len(present), len(todo), free_gb(dest), args.blob_limit))
        for row in todo[:60]:
            print("  #%-4s %-58s %7.1f MB %s"
                  % (row["num"], row["slug"], row["size_kb"] / 1024, row["license"]))
        if len(todo) > 60:
            print("  ... %d more" % (len(todo) - 60))
        return 0

    dest.mkdir(parents=True, exist_ok=True)
    results = []
    cloned = 0
    for index, row in enumerate(todo, 1):
        left = free_gb(dest)
        if left < args.min_free_gb:
            print("STOP: only %.2f GB free (< %.2f) — resume after cleanup"
                  % (left, args.min_free_gb))
            break
        print("[%3d/%3d] %-56s %7.1f MB free=%.2fGB"
              % (index, len(todo), row["slug"], row["size_kb"] / 1024, left), flush=True)
        result = clone_one(row["slug"], dest, args.timeout, args.blob_limit)
        result["num"] = row["num"]
        result["license"] = row["license"]
        results.append(result)
        if result["status"] in ("cloned", "present"):
            cloned += 1
        print("      -> %-9s %8.2f MB %ss %s"
              % (result["status"], result.get("bytes", 0) / (1024 * 1024),
                 result.get("seconds", 0), result.get("error", "")), flush=True)

    payload = {
        "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "dest": str(dest),
        "blob_limit": args.blob_limit,
        "counts": {},
        "repos": results,
    }
    for row in results:
        payload["counts"][row["status"]] = payload["counts"].get(row["status"], 0) + 1
    out = dest / MANIFEST
    out.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
    print("\nthis run: cloned=%d of %d | statuses=%s" % (cloned, len(todo), payload["counts"]))
    print("manifest:", out)
    print("free now: %.2f GB" % free_gb(dest))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
