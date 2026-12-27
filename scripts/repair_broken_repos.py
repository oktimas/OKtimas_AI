#!/usr/bin/env python3
"""Repair broken mirror checkouts without re-downloading whole repositories.

A "broken" checkout is one whose .git exists but `git rev-parse HEAD` fails —
typically a clone that was interrupted (WSL/network killed) leaving objects but
no HEAD. The cheap repair is to fetch the tip again and hard-reset to it:

    git fetch --depth 1 origin HEAD
    git reset --hard FETCH_HEAD

That resumes from whatever objects already exist rather than cloning from zero.

Disk is the constraint, so two guards apply:
  * --max-git-mb  skip checkouts whose existing .git is already large
                  (repairing blender/remotion is not worth the gigabytes)
  * --min-free-gb stop entirely when the drive falls below the threshold

Usage:
    python scripts/repair_broken_repos.py --dry-run
    python scripts/repair_broken_repos.py                 # default guards
    python scripts/repair_broken_repos.py --max-git-mb 500 --min-free-gb 3
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time

DEFAULT_DEST = r"D:\OKTIMAS_REPOS"
REPORT_NAME = "VERIFY_REPORT.json"


def dir_size_gb(path: str) -> float:
    total = 0
    for root, _dirs, files in os.walk(path):
        for f in files:
            try:
                total += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
    return total / (1024 ** 3)


def free_gb(path: str) -> float:
    try:
        return shutil.disk_usage(path).free / (1024 ** 3)
    except OSError:
        return 0.0


def git(args: list[str], cwd: str, timeout: int = 900) -> tuple[int, str]:
    # Some mirrored repos carry file names that NTFS rejects (test fixtures with
    # 'dev/...' nodes, ':' in paths, very long paths). Without these two settings
    # `git reset --hard` aborts with "error: invalid path" and the checkout stays
    # empty, so every repair of such a repo fails for a reason unrelated to git.
    base = ["-c", "core.protectNTFS=false", "-c", "core.longpaths=true"]
    try:
        p = subprocess.run(["git", *base, *args], cwd=cwd, capture_output=True, text=True,
                           timeout=timeout, stdin=subprocess.DEVNULL,
                           env={**os.environ, "GIT_TERMINAL_PROMPT": "0",
                                "GCM_INTERACTIVE": "never"})
        return p.returncode, ((p.stderr or "") + (p.stdout or "")).strip()
    except (subprocess.TimeoutExpired, OSError) as exc:
        return 1, f"error: {exc}"


def default_branch(path: str, timeout: int = 120) -> str:
    """Ask the remote which branch HEAD points at (no guesswork)."""
    code, text = git(["ls-remote", "--symref", "origin", "HEAD"], cwd=path, timeout=timeout)
    if code == 0:
        for line in text.splitlines():
            if line.startswith("ref:") and line.endswith("HEAD"):
                ref = line.split()[1]
                return ref.rsplit("/", 1)[-1]
    return ""


def repo_slug(name: str) -> str:
    return name.replace("__", "/", 1)


def repair_one(path: str, blob_limit: str, timeout: int) -> dict:
    name = os.path.basename(path)
    out = {"name": name, "path": path}
    gitdir = os.path.join(path, ".git")
    if not os.path.isdir(gitdir):
        out.update(result="skip", detail="no .git (needs a real clone)")
        return out

    url = f"https://github.com/{repo_slug(name)}.git"

    # Interrupted clones leave a .git with only objects/ (no HEAD, config or
    # refs), and git then refuses everything with "not a git repository".
    # `git init` completes the missing skeleton while KEEPING the objects that
    # were already downloaded, so the follow-up fetch only pulls what is absent.
    code, _ = git(["rev-parse", "--git-dir"], cwd=path, timeout=60)
    if code != 0:
        code, text = git(["init"], cwd=path, timeout=120)
        if code != 0:
            out.update(result="failed", detail=f"init: {text[-160:]}")
            return out
        out["init"] = True

    # 2) make sure there is an origin
    code, remotes = git(["remote", "-v"], cwd=path, timeout=60)
    if "origin" not in remotes:
        git(["remote", "add", "origin", url], cwd=path, timeout=60)

    # 3) fetch just the tip (filter keeps oversized blobs out)
    fetch_args = ["fetch", "--depth", "1", "--no-tags", "--force"]
    if blob_limit:
        fetch_args.append(f"--filter=blob:limit={blob_limit}")
    code, text = git(fetch_args + ["origin", "HEAD"], cwd=path, timeout=timeout)
    if code != 0:
        # HEAD is not always exposed as a remote ref; ask the remote which branch
        # HEAD actually points at, then fall back to the usual names.
        branch = default_branch(path, timeout=min(120, timeout))
        candidates = ([branch] if branch else []) + ["main", "master", "develop"]
        for candidate in candidates:
            c2, t2 = git(fetch_args + ["origin", candidate], cwd=path, timeout=timeout)
            if c2 == 0:
                text = t2
                code = 0
                break
        if code != 0:
            out.update(result="failed", detail=f"fetch: {text[-160:]}")
            return out

    # 4) point the working tree at what we fetched
    code, text = git(["reset", "--hard", "FETCH_HEAD"], cwd=path, timeout=600)
    if code != 0:
        out.update(result="failed", detail=f"reset: {text[-160:]}")
        return out

    code, head = git(["rev-parse", "--short", "HEAD"], cwd=path, timeout=60)
    out.update(result="repaired", head=head if code == 0 else "", detail="")
    return out


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dest", default=DEFAULT_DEST)
    ap.add_argument("--max-git-mb", type=float, default=40.0,
                    help="skip checkouts whose existing .git exceeds this (default 40)")
    ap.add_argument("--min-free-gb", type=float, default=2.0)
    ap.add_argument("--blob-limit", default="500k")
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args(argv)

    report_path = os.path.join(args.dest, REPORT_NAME)
    if not os.path.isfile(report_path):
        print(f"FAIL: no verify report at {report_path}\n"
              f"      run: python scripts/verify_mirror.py")
        return 1
    report = json.load(open(report_path, encoding="utf-8"))
    broken = report.get("broken") or []
    if not broken:
        print("nothing to repair — the report lists no broken checkouts")
        return 0

    plan, skipped = [], []
    for entry in broken:
        path = entry.get("path") or os.path.join(args.dest, entry["name"])
        if not os.path.isdir(path):
            skipped.append((entry["name"], "directory gone"))
            continue
        if entry.get("status") == "not-git":
            skipped.append((entry["name"], "no .git (needs full clone)"))
            continue
        gs = dir_size_gb(os.path.join(path, ".git")) * 1024
        if gs > args.max_git_mb:
            skipped.append((entry["name"], f".git is {gs:.0f} MB > {args.max_git_mb:.0f} MB budget"))
            continue
        plan.append((entry["name"], path, gs))

    print(f"broken listed : {len(broken)}")
    print(f"will repair   : {len(plan)}  (≤{args.max_git_mb:.0f} MB .git)")
    print(f"skipped       : {len(skipped)}")
    for name, why in skipped:
        print(f"   skip  {name:<46} {why}")
    if args.limit:
        plan = plan[: args.limit]
    if args.dry_run:
        print("\nDRY RUN — would repair:")
        for name, _p, gs in plan:
            print(f"   {name:<46} .git {gs:.1f} MB")
        return 0

    results = []
    for i, (name, path, _gs) in enumerate(plan, 1):
        free = free_gb(args.dest)
        if free < args.min_free_gb:
            print(f"STOP: {free:.2f} GB free < {args.min_free_gb} GB")
            break
        started = time.time()
        res = repair_one(path, args.blob_limit, args.timeout)
        res["seconds"] = round(time.time() - started, 1)
        results.append(res)
        mark = "ok  " if res["result"] == "repaired" else "FAIL"
        print(f"  [{i}/{len(plan)}] {mark} {name:<44} {res['result']:<9} "
              f"{res['seconds']:6.1f}s  free {free:.2f} GB  {res.get('detail', '')[:60]}",
              flush=True)

    repaired = [r for r in results if r["result"] == "repaired"]
    failed = [r for r in results if r["result"] == "failed"]
    print(f"\nrepaired {len(repaired)} / attempted {len(results)}; failed {len(failed)}")
    if repaired:
        print("re-run the sweep to refresh VERIFY_REPORT.json:")
        print("  python scripts/verify_mirror.py")
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
