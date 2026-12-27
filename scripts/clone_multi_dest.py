# -*- coding: utf-8 -*-
"""Clone a user list across ALL mirror drives — disk-aware, resumable, honest.

Why this exists: C:/D:/F: chhote hain (aur bhar jate hain) jabke Hassan ke paas
~15 GB wali 8-9 mirror drives hain (G:, S:, T:, U:, V:, W:, X:, Y:, Z:).  Purana
`clone_list.py` ek hi --dest leta hai; ye script har repo ke liye *sab se zyada
jagah wali* drive chunti hai, aur pehle se maujood checkout ko chhod deti hai.

Safety properties (same as clone_list.py)
  * resumable — kisi bhi dest me maujood clone ko dobara nahi karta
  * disk guard — --min-free-gb se neeche kisi drive par shuru nahi karta
  * per-repo timeout + pura process-tree kill (koi orphan git nahi)
  * credentials kabhi nahi maangta (GIT_TERMINAL_PROMPT=0, GIT_ASKPASS=echo)
  * adhoora directory hamesha delete hoti hai (failure par)
  * ek global manifest: brain/data/clone_multi_manifest.json

Usage
    python scripts/clone_multi_dest.py --list repo_sync/targets/x.txt --report
    python scripts/clone_multi_dest.py --list repo_sync/targets/x.txt
    python scripts/clone_multi_dest.py --list x.txt --dest G:\\OKTIMAS_REPOS --dest U:\\OKTIMAS_REPOS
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
DEFAULT_DESTS = [
    r"K:\OKTIMAS_REPOS", r"L:\OKTIMAS_REPOS", r"H:\OKTIMAS_REPOS",
    r"I:\OKTIMAS_REPOS", r"P:\OKTIMAS_REPOS", r"N:\OKTIMAS_REPOS",
    r"G:\OKTIMAS_REPOS", r"U:\OKTIMAS_REPOS", r"V:\OKTIMAS_REPOS",
    r"W:\OKTIMAS_REPOS", r"X:\OKTIMAS_REPOS", r"Y:\OKTIMAS_REPOS",
    r"Z:\OKTIMAS_REPOS", r"T:\OKTIMAS_REPOS", r"S:\OKTIMAS_REPOS",
    r"D:\OKTIMAS_REPOS", r"F:\OKTIMAS_REPOS", r"E:\OKTIMAS_REPOS",
    r"Q:\OKTIMAS_REPOS", r"O:\OKTIMAS_REPOS", r"R:\OKTIMAS_REPOS",
]


def dir_name(slug: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]", "_", slug.replace("/", "__"))[:120]


def parse_list(path: Path) -> list:
    rows = []
    try:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
    except Exception:
        return rows
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        for token in re.split(r"\t+|\||\s{2,}", line):
            token = token.strip()
            m = re.search(r"github\.com[/:]([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)", token)
            if m:
                rows.append({"slug": "%s/%s" % (m.group(1), m.group(2)), "num": None})
                break
            if SAFE_SLUG.match(token):
                rows.append({"slug": token, "num": None})
                break
    return rows


def free_gb(path: Path) -> float:
    try:
        drive = os.path.splitdrive(str(path))[0] + "\\"
        return shutil.disk_usage(drive).free / (1024 ** 3)
    except Exception:
        return 0.0


def is_cloned(path: Path) -> bool:
    """Cheap presence test — no recursive walk (mirror drives are cloud-backed)."""
    try:
        if not path.is_dir():
            return False
        with os.scandir(path) as it:
            for entry in it:
                if entry.name == ".git":
                    return True
                try:
                    if entry.is_file():
                        return True
                except OSError:
                    continue
        return (path / ".git").is_dir()
    except OSError:
        return False


def existing(slug: str, dests: list) -> str:
    name = dir_name(slug)
    for dest in dests:
        for candidate in (dest / name, dest / (name + "_meta"), dest / (name + "_lp")):
            if is_cloned(candidate):
                return str(candidate)
    return ""


def pick_dest(dests: list, min_free: float) -> Path | None:
    best, best_free = None, 0.0
    for dest in dests:
        drive = Path(os.path.splitdrive(str(dest))[0] + "\\")
        if not drive.exists():
            continue
        left = free_gb(dest)
        if left >= min_free and left > best_free:
            best, best_free = dest, left
    return best


def kill_tree(pid: int) -> None:
    try:
        subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"],
                       capture_output=True, timeout=20)
    except Exception:
        pass


def clone_one(slug: str, dest: Path, timeout: int, blob_limit: str) -> dict:
    target = dest / dir_name(slug)
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_ASKPASS="echo",
               GIT_LFS_SKIP_SMUDGE="1")
    cmd = ["git", "-c", "credential.helper=", "-c", "core.longpaths=true", "-c",
           "core.autocrlf=false", "clone", "--depth", "1", "--single-branch",
           "--no-tags", "--quiet"]
    if blob_limit and blob_limit.lower() not in ("off", "none", "0"):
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
        return {"slug": slug, "status": "cloned", "seconds": round(time.time() - started, 1),
                "dest": str(dest)}
    except OSError as exc:
        shutil.rmtree(target, ignore_errors=True)
        return {"slug": slug, "status": "error", "error": str(exc)[:160]}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Clone a list across all mirror drives")
    ap.add_argument("--list", required=True)
    ap.add_argument("--dest", action="append", default=[])
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--blob-limit", default="1m")
    ap.add_argument("--min-free-gb", type=float, default=1.5)
    ap.add_argument("--manifest", default="",
                    help="manifest path override (default brain/data/clone_multi_manifest.json)")
    ap.add_argument("--report", action="store_true")
    args = ap.parse_args(argv)

    dests = [Path(p) for p in (args.dest or DEFAULT_DESTS)]
    live = [d for d in dests if Path(os.path.splitdrive(str(d))[0] + "\\").exists()]
    rows = parse_list(Path(args.list))
    if not rows:
        print("no slugs parsed from", args.list)
        return 2
    present = [r for r in rows if existing(r["slug"], live)]
    todo = [r for r in rows if not existing(r["slug"], live)]
    if args.limit:
        todo = todo[: args.limit]
    capacity = " · ".join("%s %.1fGB" % (os.path.splitdrive(str(d))[0], free_gb(d))
                          for d in live)
    print("list=%s total=%d present=%d todo=%d" % (Path(args.list).name, len(rows),
                                                   len(present), len(todo)))
    print("mirrors: %s" % capacity)
    if args.report:
        for r in todo[:30]:
            print("  %s" % r["slug"])
        if len(todo) > 30:
            print("  ... %d more" % (len(todo) - 30))
        return 0

    results = []
    for index, row in enumerate(todo, 1):
        dest = pick_dest(live, args.min_free_gb)
        if dest is None:
            print("STOP: koi bhi mirror %.1f GB free nahi rakhta" % args.min_free_gb, flush=True)
            break
        print("[%3d/%3d] %-58s -> %s (%.1fGB free)"
              % (index, len(todo), row["slug"], os.path.splitdrive(str(dest))[0],
                 free_gb(dest)), flush=True)
        res = clone_one(row["slug"], dest, args.timeout, args.blob_limit)
        res["num"] = row["num"]
        results.append(res)
        print("      -> %-9s %ss %s" % (res["status"], res.get("seconds", 0),
                                        res.get("error", "")), flush=True)

    counts = {}
    for r in results:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    payload = {"generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
               "list": str(args.list), "counts": counts, "repos": results}
    out = (Path(args.manifest) if args.manifest
           else ROOT / "brain" / "data" / "clone_multi_manifest.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    try:
        out.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
    except OSError as exc:
        print("manifest write failed:", exc)
    try:
        shown = out.resolve().relative_to(ROOT)
    except ValueError:
        shown = out
    print("\n%s -> %s" % (counts, shown))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
