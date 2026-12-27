#!/usr/bin/env python3
"""Verify the local agent-repo mirror: is each checkout actually usable?

Read-only. It answers three questions per repository that the clone log cannot:

  1. Is it a real git checkout?      (.git present AND `git rev-parse HEAD` works)
  2. Is there a working tree?        (files present, not an empty skeleton)
  3. Is it blob-limited?             (a partial clone whose big blobs were skipped
                                      by --filter=blob:limit, i.e. some files missing)

Blob-limited checkouts are NOT failures — they were a deliberate disk-saving
choice — but the agent should know which ones need `git checkout -- .` before a
missing file can be read.

Usage:
    python scripts/verify_mirror.py                  # whole mirror
    python scripts/verify_mirror.py --limit 50       # quick sample
    python scripts/verify_mirror.py --only-broken    # print failures only
    python scripts/verify_mirror.py --json out.json
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone

DEFAULT_DEST = r"D:\OKTIMAS_REPOS"
REPORT_NAME = "VERIFY_REPORT.json"
FILE_COUNT_CAP = 5000  # counting 1.7M files would dominate the runtime


def git(args: list[str], cwd: str, timeout: int = 25) -> tuple[int, str]:
    try:
        proc = subprocess.run(
            ["git", *args], cwd=cwd, capture_output=True, text=True,
            timeout=timeout, stdin=subprocess.DEVNULL,
        )
        return proc.returncode, (proc.stdout or "").strip()
    except (subprocess.TimeoutExpired, OSError) as exc:
        return 1, f"error: {exc}"


def count_files(path: str, cap: int = FILE_COUNT_CAP) -> tuple[int, bool]:
    """Count working-tree files (excluding .git), stopping at the cap."""
    n = 0
    for root, dirs, files in os.walk(path):
        dirs[:] = [d for d in dirs if d != ".git"]
        n += len(files)
        if n >= cap:
            return n, True
    return n, False


def is_blob_limited(path: str) -> bool:
    """A partial clone marks itself promisor in its git config."""
    cfg = os.path.join(path, ".git", "config")
    try:
        with open(cfg, encoding="utf-8", errors="ignore") as fh:
            text = fh.read()
    except OSError:
        return False
    return "promisor" in text or "partialclonefilter" in text.lower()


def verify_repo(path: str) -> dict:
    out = {"path": path, "name": os.path.basename(path)}
    if not os.path.isdir(path):
        out.update(status="missing", detail="directory gone")
        return out
    if not os.path.isdir(os.path.join(path, ".git")):
        files, _ = count_files(path)
        out.update(status="not-git", files=files, detail="no .git directory")
        return out

    code, head = git(["rev-parse", "--short", "HEAD"], cwd=path)
    if code != 0 or not head:
        out.update(status="broken", detail=f"rev-parse failed: {head[:120]}")
        return out

    branch_code, branch = git(["rev-parse", "--abbrev-ref", "HEAD"], cwd=path)
    files, capped = count_files(path)
    limited = is_blob_limited(path)

    out.update(
        head=head,
        branch=branch if branch_code == 0 else "",
        files=files,
        files_capped=capped,
        blob_limited=limited,
    )
    if files == 0:
        out.update(status="empty-tree", detail="HEAD ok but working tree has no files")
    elif limited:
        out.update(status="ok-partial", detail="blob-limited clone: some large files may be absent")
    else:
        out.update(status="ok")
    return out


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dest", default=DEFAULT_DEST)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--only-broken", action="store_true")
    ap.add_argument("--json", default="")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)

    if not os.path.isdir(args.dest):
        print(f"FAIL: mirror not found: {args.dest}")
        return 1

    dirs = sorted(
        d for d in os.listdir(args.dest)
        if os.path.isdir(os.path.join(args.dest, d)) and not d.startswith(("_", "$"))
    )
    if args.limit:
        dirs = dirs[: args.limit]

    started = time.time()
    results = []
    counts: dict[str, int] = {}
    for i, name in enumerate(dirs, 1):
        res = verify_repo(os.path.join(args.dest, name))
        results.append(res)
        counts[res["status"]] = counts.get(res["status"], 0) + 1
        if not args.quiet and i % 100 == 0:
            print(f"  {i}/{len(dirs)}  ({time.time() - started:.0f}s)  {counts}", flush=True)

    elapsed = time.time() - started
    total_files = sum(r.get("files", 0) for r in results)
    broken = [r for r in results if r["status"] in ("broken", "not-git", "empty-tree", "missing")]

    payload = {
        "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "dest": args.dest,
        "checked": len(results),
        "elapsed_seconds": round(elapsed, 1),
        "counts": counts,
        "files_counted": total_files,
        "broken": broken,
        "repos": results,
    }
    report_path = os.path.join(args.dest, REPORT_NAME)
    try:
        with open(report_path, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=1, ensure_ascii=False)
    except OSError as exc:
        print(f"WARN: report not written ({exc})")
        report_path = ""

    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=1, ensure_ascii=False)

    print()
    print(f"checked   : {len(results)} checkouts in {elapsed:.0f}s")
    for status, n in sorted(counts.items(), key=lambda kv: -kv[1]):
        print(f"  {status:<14} {n}")
    print(f"files seen: {total_files:,} (capped at {FILE_COUNT_CAP}/repo)")
    if report_path:
        print(f"report    : {report_path}")

    if broken:
        print(f"\nBROKEN ({len(broken)}):")
        for r in broken[:25]:
            print(f"  {r['name']:<46} {r['status']}: {r.get('detail', '')[:70]}")
        if len(broken) > 25:
            print(f"  … +{len(broken) - 25} more (see the report)")

    if args.only_broken and not broken:
        print("\nno broken checkouts")
    # exit 1 only when something is actually broken
    return 1 if broken else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
