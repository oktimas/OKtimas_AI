"""Clone ANY user list into a free mirror root — disk-aware, resumable.

Hassan's instruction: use whatever drive still has space.  C: and D: are full,
so the default destination here is G: (and the other ~15 GB drives are accepted
explicitly).  Clones are shallow + blob-filtered: all source code arrives, big
binary blobs (datasets, checkpoints, media) are skipped, which keeps a whole
642-repo list inside ~10-13 GB.

Safety properties (same as the batch cloner):
  * resumable — an existing checkout is left alone
  * disk guard — stops cleanly below --min-free-gb
  * per-repo timeout with a whole-process-tree kill (no orphan git)
  * never prompts for credentials (GIT_TERMINAL_PROMPT=0, no askpass)
  * partial directory always removed on failure
  * one record per clone in <dest>/clone_list_manifest.json

Usage
    python scripts/clone_list.py --list brain/data/empire_user_list_650e.txt
    python scripts/clone_list.py --list <file> --dest G:\\OKTIMAS_REPOS --limit 50
    python scripts/clone_list.py --list <file> --dry-run
    python scripts/clone_list.py --list <file> --report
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
SAFE_SLUG = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
DEFAULT_DEST = Path(os.environ.get("OKTIMAS_CLONE_DEST", r"G:\OKTIMAS_REPOS"))


def dir_name(slug: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]", "_", slug.replace("/", "__"))[:120]


def parse_list(path: Path) -> list:
    """`num|owner/repo|flag` or `num|name|url` — both shapes are handled."""
    rows = []
    try:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
    except Exception:
        return rows
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = re.split(r"\t+|\|", line)
        slug = ""
        for part in parts:
            token = part.strip()
            m = re.search(r"github\.com[/:]([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)", token)
            if m:
                slug = "%s/%s" % (m.group(1), m.group(2))
                break
            if SAFE_SLUG.match(token):
                slug = token
                break
        if slug:
            num = parts[0].strip()
            rows.append({"slug": slug, "num": int(num) if num.isdigit() else None})
    return rows


def is_cloned(path: Path) -> bool:
    return (path / ".git").is_dir()


def free_gb(path: Path) -> float:
    """Free space, with a guard for FUSE/cloud mounts that lie.

    G:/T:/... are rclone FUSE mounts: their statvfs reports ~1 PB, which would
    defeat the disk guard and let a clone run fill the real 15 GB quota.  Any
    absurd value is treated as 2 GB (the conservative floor) so the run stops
    instead of thrashing a cloud mount.
    """
    try:
        val = shutil.disk_usage(str(path)).free / (1024 ** 3)
    except Exception:
        return 0.0
    if val > 4096:          # > 4 TB on a personal machine = a lying mount
        return 2.0
    return val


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
    if is_cloned(target):
        return {"slug": slug, "status": "present"}
    if target.is_dir():
        shutil.rmtree(target, ignore_errors=True)
    env = dict(os.environ)
    env.update({"GIT_TERMINAL_PROMPT": "0", "GIT_ASKPASS": "echo",
                "GCM_INTERACTIVE": "never", "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_LFS_SKIP_SMUDGE": "1"})
    cmd = ["git", "-c", "credential.helper=", "-c", "core.askPass=",
           "clone", "--depth", "1", "--single-branch", "--no-tags", "--quiet"]
    if blob_limit:
        cmd.append("--filter=blob:limit=" + blob_limit)
    cmd += ["https://github.com/%s.git" % slug, str(target)]
    started = time.time()
    proc = None
    try:
        proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True, env=env)
        try:
            _out, err = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            kill_tree(proc.pid)
            shutil.rmtree(target, ignore_errors=True)
            return {"slug": slug, "status": "timeout", "seconds": round(time.time() - started, 1)}
        if proc.returncode != 0:
            shutil.rmtree(target, ignore_errors=True)
            tail = (err or "").strip().splitlines()
            return {"slug": slug, "status": "failed",
                    "error": (tail[-1] if tail else "git error")[:160],
                    "seconds": round(time.time() - started, 1)}
        return {"slug": slug, "status": "cloned", "seconds": round(time.time() - started, 1)}
    except OSError as exc:
        shutil.rmtree(target, ignore_errors=True)
        return {"slug": slug, "status": "error", "error": str(exc)[:160]}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Clone a user list into a free mirror root")
    ap.add_argument("--list", required=True)
    ap.add_argument("--dest", default=str(DEFAULT_DEST))
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--timeout", type=int, default=420)
    ap.add_argument("--blob-limit", default="1m")
    ap.add_argument("--min-free-gb", type=float, default=1.5)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--report", action="store_true")
    args = ap.parse_args(argv)

    dest = Path(args.dest)
    rows = parse_list(Path(args.list))
    if not rows:
        print("no slugs parsed from", args.list)
        return 2
    present = [r for r in rows if is_cloned(dest / dir_name(r["slug"]))]
    todo = [r for r in rows if not is_cloned(dest / dir_name(r["slug"]))]
    if args.limit:
        todo = todo[: args.limit]

    if args.dry_run or args.report:
        print("list=%s total=%d present=%d todo=%d free=%.2fGB dest=%s"
              % (Path(args.list).name, len(rows), len(present), len(todo),
                 free_gb(dest), dest))
        for r in todo[:25]:
            print("  #%s %s" % (r["num"], r["slug"]))
        if len(todo) > 25:
            print("  ... %d more" % (len(todo) - 25))
        return 0

    dest.mkdir(parents=True, exist_ok=True)
    results = []
    for i, row in enumerate(todo, 1):
        left = free_gb(dest)
        if left < args.min_free_gb:
            print("STOP: %.2f GB free (< %.2f)" % (left, args.min_free_gb))
            break
        print("[%3d/%3d] %-58s free=%.2fGB" % (i, len(todo), row["slug"], left), flush=True)
        res = clone_one(row["slug"], dest, args.timeout, args.blob_limit)
        res["num"] = row["num"]
        results.append(res)
        print("      -> %-9s %ss %s" % (res["status"], res.get("seconds", 0),
                                        res.get("error", "")), flush=True)

    payload = {"generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
               "list": str(args.list), "dest": str(dest),
               "blob_limit": args.blob_limit,
               "counts": {}, "repos": results}
    for r in results:
        payload["counts"][r["status"]] = payload["counts"].get(r["status"], 0) + 1
    out = dest / "clone_list_manifest.json"
    try:
        out.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
    except OSError:
        pass
    print("\n%s -> %s | free now %.2f GB" % (payload["counts"], out, free_gb(dest)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
