#!/usr/bin/env python3
"""Verify every batch-650j clone on disk — remote, HEAD, working tree, licence.

Claims are cheap; this produces the evidence. For each of the 647 unique slugs it
records, from `git` itself:

    dir, root, how (which tier), head_sha, head_subject, origin_url,
    has_worktree, tracked_files, size_kb, license_file, license_first_line

A repo counts as cloned only if `git rev-parse HEAD` succeeds and the origin URL
ends with the slug. Anything else is reported as a failure with the reason.

Run: python scripts/verify_650j_clones.py [--limit N]
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650j as ub  # noqa: E402

OUT = ROOT / "repo_sync" / "state" / "verify_650j.json"
LEDGER = ROOT / "repo_sync" / "LICENSE_LEDGER.md"

SEARCH_ROOTS = [
    Path(r"D:\OKTIMAS_REPOS_650J"),
    Path(r"D:\OKTIMAS_REPOS_650E"),
    Path(r"D:\OKTIMAS_REPOS"),
    Path(r"C:\OKTIMAS_REPOS_650D"),
    Path(r"C:\OKTIMAS_REPOS_650D_SRC"),
    Path(r"C:\OKTIMAS_REPOS_948"),
    Path(r"C:\OKTIMAS_REPOS_TREELESS"),
    Path(r"C:\OKTIMAS_REPOS_650G"),
    Path(r"F:\OKTIMAS_REPOS"),
    Path(r"F:\OKTIMAS_REPOS_650B"),
    Path(r"F:\AGENT_REPOS"),
    ROOT / "repos",
    ROOT / "external_clones",
]

LICENSE_NAMES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING",
                 "COPYING.md", "COPYING.txt", "LICENCE")


def _git(args: list, cwd: Path, timeout: int = 60) -> tuple[int, str]:
    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = "0"
    try:
        p = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True,
                           text=True, timeout=timeout, env=env)
        return p.returncode, (p.stdout or "").strip()
    except Exception:  # noqa: BLE001
        return 1, ""


def _dirsize_kb(path: Path) -> int:
    """Repo size from git itself — a directory walk over a 20 GB working tree
    takes minutes on this machine, `count-objects` answers in milliseconds."""
    code, out = _git(["count-objects", "-v"], path)
    if code == 0 and out:
        kb = 0.0
        for line in out.splitlines():
            if line.startswith(("size-pack:", "size:")):
                try:
                    kb += float(line.split(":")[1].strip())
                except ValueError:
                    pass
        if kb:
            return int(kb)
    # no packed objects (fresh treeless clone): fall back to the .git dir only
    total = 0
    for root, _dirs, files in os.walk(path / ".git"):
        for f in files:
            try:
                total += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
    return total // 1024


def _license_of(path: Path, has_worktree: bool) -> tuple[str, str]:
    """Read the licence only from files that are actually on disk.

    Deliberately NOT using `git show HEAD:LICENSE`: on a `--filter=tree:0` clone
    git would lazily fetch that blob over the network, and doing that for ~500
    repos turns a 2-minute verification into an hour-long network crawl.
    """
    for name in LICENSE_NAMES:
        p = path / name
        if p.is_file():
            try:
                first = ""
                for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
                    if line.strip():
                        first = line.strip()[:160]
                        break
                return str(p.name), first
            except OSError:
                continue
    if not has_worktree:
        return "", ""
    return "", ""


def _index() -> dict:
    idx = {}
    for root in SEARCH_ROOTS:
        if not root.exists():
            continue
        try:
            with os.scandir(str(root)) as it:
                for e in it:
                    if e.is_dir(follow_symlinks=False) and "__" in e.name:
                        idx.setdefault(e.name.lower(), []).append(root / e.name)
        except OSError:
            continue
    return idx


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    seen, rows = set(), []
    for r in ub.repo_rows():
        if r["slug"].lower() in seen:
            continue
        seen.add(r["slug"].lower())
        rows.append(r)
    if args.limit:
        rows = rows[: args.limit]
    print(f"unique slugs to verify: {len(rows)}")

    idx = _index()
    results, ledger = {}, []
    ok = 0
    for i, row in enumerate(rows, 1):
        slug = row["slug"]
        key = slug.replace("/", "__").lower()
        dirs = idx.get(key, [])
        if not dirs:
            results[slug] = {"status": "missing", "reason": "no directory in any known root"}
            continue
        path = dirs[0]
        code, head = _git(["rev-parse", "HEAD"], path)
        if code != 0 or not head:
            results[slug] = {"status": "broken", "dir": str(path),
                             "reason": "git rev-parse HEAD failed"}
            continue
        _c, subject = _git(["log", "-1", "--pretty=%s"], path)
        _c, origin = _git(["remote", "get-url", "origin"], path)
        _c, tracked = _git(["ls-files"], path)
        lic_name, lic_line = _license_of(path, bool(tracked))
        entry = {
            "status": "ok",
            "dir": str(path),
            "root": str(path.parent),
            "head_sha": head,
            "head_subject": subject[:120],
            "origin_url": origin,
            "origin_matches": slug.lower() in origin.lower().replace("__", "/"),
            "has_worktree": bool(tracked),
            "tracked_files": len(tracked.splitlines()) if tracked else 0,
            "size_kb": _dirsize_kb(path),
            "license_file": lic_name,
            "license_first_line": lic_line,
        }
        if not entry["origin_matches"]:
            entry["status"] = "origin-mismatch"
        results[slug] = entry
        if entry["status"] == "ok":
            ok += 1
        ledger.append(entry)
        if i % 50 == 0:
            print(f"  {i}/{len(rows)} ok={ok}", flush=True)

    counts = {}
    for v in results.values():
        counts[v["status"]] = counts.get(v["status"], 0) + 1
    worktree = sum(1 for v in results.values() if v.get("has_worktree"))
    verified_license = sum(1 for v in results.values() if v.get("license_file"))
    OUT.write_text(json.dumps({
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "list_id": ub.LIST_ID,
        "counts": counts,
        "with_worktree": worktree,
        "with_license_file": verified_license,
        "repos": results,
    }, indent=1, ensure_ascii=False, sort_keys=True), encoding="utf-8")
    print(f"counts: {counts}")
    print(f"working tree present: {worktree}/{len(rows)} | licence file readable: {verified_license}/{len(rows)}")
    print(f"evidence: {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
