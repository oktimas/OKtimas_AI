#!/usr/bin/env python3
"""Clone Hassan's eleventh list (650v11) — treeless, disk-safe, resumable.

Disk reality on this machine: C: has ~2 GB free, D: ~4 GB, F: <1 GB.  A full
source clone of ~200 repos does not fit, so every repo is cloned **treeless**:

    git clone --depth 1 --filter=tree:0 --no-checkout

That downloads the commit graph + HEAD only (~30 KB per repo).  The full source
is fetched on demand inside the clone with:

    git -C <dir> sparse-checkout set .    (or: git checkout HEAD -- .)

Nothing is overwritten: a repo already present in any known clone root is
recorded as `already-cloned`.  State is written every few repos, so an
interrupted run resumes where it stopped.

    python scripts/clone_batch_650v11.py --dry-run
    python scripts/clone_batch_650v11.py --workers 4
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

from brain import user_batch_650v11 as ub  # noqa: E402

ROOT_DIR = Path(r"C:\OKTIMAS_REPOS_650V11")
STATE = ROOT / "repo_sync" / "state" / "clone_650v11.json"
SCAN_ROOTS = [
    ROOT_DIR,
    Path(r"C:\OKTIMAS_REPOS_650D"),
    Path(r"C:\OKTIMAS_REPOS_650D_SRC"),
    Path(r"C:\OKTIMAS_REPOS_948"),
    Path(r"C:\OKTIMAS_REPOS_TREELESS"),
    Path(r"F:\OKTIMAS_REPOS"),
    Path(r"F:\OKTIMAS_REPOS_948"),
    Path(r"F:\AGENT_REPOS"),
    Path(r"D:\OKTIMAS_REPOS"),
]
DISK_FLOOR_GB = 0.5
LOCK = threading.Lock()


def _free_gb(path: Path) -> float:
    try:
        return shutil.disk_usage(str(path)).free / (1024 ** 3)
    except Exception:
        return 0.0


def _existing() -> dict:
    out: dict = {}
    for root in SCAN_ROOTS:
        if not root.exists():
            continue
        try:
            with os.scandir(str(root)) as it:
                for entry in it:
                    if entry.is_dir(follow_symlinks=False) and "__" in entry.name:
                        out.setdefault(entry.name.replace("__", "/", 1).lower(),
                                       {"dir": entry.name, "root": str(root)})
        except Exception:
            continue
    return out


def _run(cmd: list[str], timeout: int = 300) -> tuple[int, str]:
    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["GIT_ASKPASS"] = "echo"
    try:
        proc = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=timeout)
        return proc.returncode, (proc.stderr or proc.stdout or "")[-300:]
    except subprocess.TimeoutExpired:
        return 124, "timeout"
    except Exception as exc:  # noqa: BLE001
        return 1, str(exc)[:200]


def clone_one(slug: str) -> dict:
    owner, _, repo = slug.partition("/")
    dest = ROOT_DIR / f"{owner}__{repo}"
    if dest.exists() and (dest / ".git").exists():
        return {"status": "already-cloned", "dir": str(dest)}
    if dest.exists():
        shutil.rmtree(dest, ignore_errors=True)
    url = f"https://github.com/{slug}.git"
    code, err = _run(["git", "-c", "credential.helper=", "clone", "--depth", "1",
                      "--filter=tree:0", "--no-checkout", "--single-branch",
                      "--no-tags", url, str(dest)], timeout=420)
    if code != 0:
        shutil.rmtree(dest, ignore_errors=True)
        return {"status": "failed", "code": code, "error": err}
    head_code, head = _run(["git", "-C", str(dest), "rev-parse", "HEAD"], timeout=60)
    return {"status": "cloned", "strategy": "treeless",
            "dir": str(dest),
            "head": head.strip() if head_code == 0 else ""}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    rows: dict = {}
    for r in ub.repo_rows():
        rows.setdefault(r["slug"].lower(), r)
    have = _existing()
    todo = [r for r in sorted(rows.values(), key=lambda r: r["slug"].lower())
            if r["slug"].lower() not in have]
    if args.limit:
        todo = todo[: args.limit]

    print("verified distinct repos: %d | already cloned: %d | to clone: %d"
          % (len(rows), len(rows) - len(todo), len(todo)))
    print("C: free %.2f GB | target %s" % (_free_gb(Path("C:/")), ROOT_DIR))
    if args.dry_run:
        for r in todo[:20]:
            print("  +", r["slug"])
        print("dry-run: nothing cloned")
        return 0

    ROOT_DIR.mkdir(parents=True, exist_ok=True)
    state = {"generated_at": "", "root": str(ROOT_DIR), "repos": {}}
    if STATE.exists():
        try:
            state = json.loads(STATE.read_text(encoding="utf-8"))
        except Exception:
            pass
    state["repos"].update(have)

    def work(row):
        if _free_gb(Path("C:/")) < DISK_FLOOR_GB:
            return row["slug"], {"status": "skipped-disk-low"}
        res = clone_one(row["slug"])
        with LOCK:
            state["repos"][row["slug"].lower()] = {"user_num": row["num"], **res}
            state["generated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
            if len(state["repos"]) % 10 == 0:
                STATE.write_text(json.dumps(state, indent=1, ensure_ascii=False), encoding="utf-8")
        return row["slug"], res

    counts: dict = {}
    done = 0
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for slug, res in pool.map(work, todo):
            done += 1
            counts[res["status"]] = counts.get(res["status"], 0) + 1
            if done % 10 == 0:
                print("  %d/%d %s free=%.2fGB" % (done, len(todo), counts,
                                                  _free_gb(Path("C:/"))), flush=True)

    state["generated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    STATE.write_text(json.dumps(state, indent=1, ensure_ascii=False), encoding="utf-8")
    print("summary:", counts)
    print("state:", STATE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
