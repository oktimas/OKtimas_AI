#!/usr/bin/env python3
"""Fill the gap: clone canon repos that are missing from the primary mirror.

The canon is larger than one drive can hold here, so this splits the mirror:

  primary   D:\\OKTIMAS_REPOS   - whatever is already there is left untouched
  secondary F:\\AGENT_REPOS     - only the repos missing from the primary go here

For every slug in the (frozen) canon it asks the primary mirror first; if the
repo is readable there it is skipped, otherwise it is cloned into the secondary
root. That keeps each repo on disk exactly once and never re-downloads.

Usage:
    python scripts/mirror_fill.py --specs docs/canon_snapshot_2026-12-10.json --dry-run
    python scripts/mirror_fill.py --specs docs/canon_snapshot_2026-12-10.json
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

PRIMARY = r"D:\OKTIMAS_REPOS"
SECONDARY = r"F:\AGENT_REPOS"
LOG = r"D:\oktimas_scratch\fill_log.txt"


def log(msg: str) -> None:
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    try:
        with open(LOG, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    except OSError:
        pass


def dir_name(slug: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]", "_", slug.replace("/", "__"))[:120]


def has_code(path: str, cap: int = 1) -> bool:
    n = 0
    try:
        for root, dirs, files in os.walk(path):
            dirs[:] = [d for d in dirs if d != ".git"]
            n += len(files)
            if n >= cap:
                return True
    except OSError:
        return False
    return False


def load_slugs(specs: str) -> list[str]:
    rows = json.load(open(specs, encoding="utf-8"))
    out, seen = [], set()
    for r in rows:
        slug = str(r.get("slug") or "").strip()
        if "/" in slug and slug not in seen:
            seen.add(slug)
            out.append(slug)
    return sorted(out)


def clone(slug: str, dest: str, blob_limit: str, timeout: int) -> tuple[str, str]:
    target = os.path.join(dest, dir_name(slug))
    if os.path.isdir(target):
        shutil.rmtree(target, ignore_errors=True)
        if os.path.isdir(target):
            return "skip", "leftover dir could not be removed"
    cmd = ["git", "-c", "credential.helper=", "-c", "core.askPass=",
           "-c", "core.protectNTFS=false", "-c", "core.longpaths=true",
           "clone", "--depth", "1", "--single-branch", "--no-tags", "--quiet"]
    if blob_limit:
        cmd.append(f"--filter=blob:limit={blob_limit}")
    cmd += [f"https://github.com/{slug}.git", target]
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GIT_ASKPASS": "echo",
           "GCM_INTERACTIVE": "never", "GIT_LFS_SKIP_SMUDGE": "1"}
    try:
        p = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True,
                           text=True, timeout=timeout, env=env)
    except subprocess.TimeoutExpired:
        shutil.rmtree(target, ignore_errors=True)
        return "timeout", f">{timeout}s"
    except OSError as exc:
        return "error", str(exc)[:120]
    if p.returncode != 0:
        shutil.rmtree(target, ignore_errors=True)
        err = ((p.stderr or "") + (p.stdout or "")).strip().splitlines()
        return "failed", (err[-1] if err else "git error")[:150]
    return "cloned", ""


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--specs", required=True)
    ap.add_argument("--primary", default=PRIMARY)
    ap.add_argument("--secondary", default=SECONDARY)
    ap.add_argument("--blob-limit", default="100k")
    ap.add_argument("--timeout", type=int, default=240)
    ap.add_argument("--min-free-gb", type=float, default=1.0)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    if not os.path.isdir(args.secondary):
        try:
            os.makedirs(args.secondary, exist_ok=True)
        except OSError as exc:
            print(f"FAIL: cannot create {args.secondary}: {exc}")
            return 1

    slugs = load_slugs(args.specs)
    missing = [s for s in slugs if not has_code(os.path.join(args.primary, dir_name(s)))]
    log(f"canon={len(slugs)} missing_from_primary={len(missing)}")

    if args.dry_run:
        free = shutil.disk_usage(args.secondary).free / (1024 ** 3)
        log(f"DRY RUN — would clone {len(missing)} into {args.secondary} (free {free:.1f} GB)")
        return 0

    done = 0
    counts: dict[str, int] = {}
    for slug in (missing[: args.limit] if args.limit else missing):
        free = shutil.disk_usage(args.secondary).free / (1024 ** 3)
        if free < args.min_free_gb:
            log(f"STOP: secondary below {args.min_free_gb} GB ({free:.2f} GB)")
            break
        status, detail = clone(slug, args.secondary, args.blob_limit, args.timeout)
        counts[status] = counts.get(status, 0) + 1
        done += 1
        if status == "cloned":
            log(f"[{done}] ok   {slug}")
        elif status != "skip":
            log(f"[{done}] {status:<8} {slug}  {detail}")
        if done % 25 == 0:
            log(f"checkpoint {done} — {counts} free={free:.1f} GB")

    log(f"done: {counts}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
