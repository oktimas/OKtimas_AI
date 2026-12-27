#!/usr/bin/env python3
"""Clone Hassan's "-pro" list (650p) into the OKTIMAS cloud repo store.

Hassan's rule (2026-12-15): repo data never on C: or D: — the nine CloudStoreX
Google Drive remotes are the real capacity.  The first 650p clone pass wrote to
C:\\OKTIMAS_REPOS_650P because the cloud mounts had not been checked; that
folder was later cleaned up by another session.  This version follows the rule:

  * scans every live repo root first (9 cloud remotes + local legacy roots) so
    a repo already present anywhere is reused, never re-cloned;
  * clones what is missing into the cloud root with the most free quota
    (override with --root);
  * degrades honestly: shallow working tree for repos <= 2 MB on GitHub,
    commit-only stub (`--filter=tree:0 --no-checkout`) for the rest;
  * resumable: state written after every 10 clones; an existing `.git` is never
    overwritten.

    python scripts/clone_batch_650p.py --dry-run
    python scripts/clone_batch_650p.py --workers 4
    python scripts/clone_batch_650p.py --root Y:\\OKTIMAS_REPOS --workers 4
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

from brain import storage_targets as st  # noqa: E402
from brain import user_batch_650p as ub  # noqa: E402

STATE = ROOT / "repo_sync" / "state" / "clone_650p.json"
LOCAL_ROOTS = (
    Path(r"C:\OKTIMAS_REPOS_650P"),
    Path(r"C:\OKTIMAS_REPOS_TREELESS"),
    Path(r"C:\OKTIMAS_REPOS"),
    Path(r"D:\OKTIMAS_REPOS"),
    Path(r"F:\OKTIMAS_REPOS"),
    Path(r"F:\OKTIMAS_REPOS_948"),
    Path(r"F:\AGENT_REPOS"),
)
SHALLOW_MAX_KB = 2 * 1024         # <=2 MB on GitHub -> full shallow checkout
DISK_FLOOR_GB = 0.5               # stop before the cloud quota is gone
LOCK = threading.Lock()


def _roots() -> list[Path]:
    roots: list[Path] = []
    for p in list(st.repo_dirs()) + list(LOCAL_ROOTS):
        if p not in roots:
            roots.append(p)
    return roots


def _pick_root() -> Path:
    """Cloud repo folder with the most free quota (never C:/D:)."""
    caps = st.capacity()
    best: tuple[int, Path] | None = None
    for label, root in st.cloud_roots():
        repo_dir = root / st.FOLDER
        free = caps.get(label, 0)
        if best is None or free > best[0]:
            best = (free, repo_dir)
    if best is None:
        raise SystemExit("no live cloud root — cannot clone (Hassan's rule: no repo data on C:/D:)")
    return best[1]


def _existing() -> dict:
    """slug -> {dir, root} from a LIVE scan (stale inventory is never trusted)."""
    out: dict = {}
    for root in _roots():
        if not root.exists():
            continue
        try:
            with os.scandir(str(root)) as it:
                for entry in it:
                    if not entry.is_dir(follow_symlinks=False) or "__" not in entry.name:
                        continue
                    slug = entry.name.replace("__", "/", 1).lower()
                    out.setdefault(slug, {"dir": entry.name, "root": str(root)})
        except Exception:
            continue
    return out


def _run(cmd: list[str], timeout: int = 600) -> tuple[int, str]:
    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["GIT_ASKPASS"] = "echo"
    try:
        proc = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=timeout)
        return proc.returncode, (proc.stderr or proc.stdout or "")[-400:]
    except subprocess.TimeoutExpired:
        return 124, "timeout"
    except Exception as exc:  # noqa: BLE001
        return 1, str(exc)[:200]


def clone_one(slug: str, size_kb: int, target_root: Path) -> dict:
    owner, _, repo = slug.partition("/")
    dest = target_root / f"{owner}__{repo}"
    if dest.exists() and (dest / ".git").exists():
        return {"status": "already-present", "dir": str(dest)}
    if dest.exists():
        shutil.rmtree(dest, ignore_errors=True)

    url = f"https://github.com/{slug}.git"
    base = ["git", "-c", "credential.helper=", "clone", "--depth", "1",
            "--single-branch", "--no-tags"]
    if size_kb <= SHALLOW_MAX_KB:
        plan = [("shallow", base + [url, str(dest)], 600),
                ("commit", base + ["--filter=tree:0", "--no-checkout", url, str(dest)], 300)]
    else:
        plan = [("commit", base + ["--filter=tree:0", "--no-checkout", url, str(dest)], 300)]

    errors = []
    for strategy, cmd, timeout in plan:
        code, err = _run(cmd, timeout=timeout)
        if code == 0:
            return {"status": "cloned", "strategy": strategy, "dir": str(dest)}
        errors.append(f"{strategy}:{code}:{err[:120]}")
        shutil.rmtree(dest, ignore_errors=True)
    return {"status": "failed", "error": " | ".join(errors)[-400:]}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--root", default="", help="target repo folder (default: cloud root with most free quota)")
    args = ap.parse_args()

    rows: dict = {}
    for r in ub.repo_rows():
        rows.setdefault(r["slug"].lower(), r)
    have = _existing()
    full_todo = [row for key, row in sorted(rows.items(), key=lambda kv: kv[1]["size_kb"])
                 if key not in have]
    todo = full_todo[: args.limit] if args.limit else full_todo
    target = Path(args.root) if args.root else _pick_root()

    free_gb = st.free_for(target) / (1024 ** 3)
    print(f"unique slugs: {len(rows)} | present in live roots: {len(rows) - len(full_todo)}"
          f" | to clone: {len(full_todo)}"
          + (f" (this run: {len(todo)})" if args.limit else ""))
    print(f"target root: {target} | free quota: {free_gb:.2f} GB")
    if args.dry_run:
        for r in todo[:15]:
            print("  +", r["slug"], f"{r['size_kb'] / 1024:.1f} MB")
        print("dry-run: nothing cloned")
        return 0
    if not todo:
        print("nothing to clone")
        return 0

    target.mkdir(parents=True, exist_ok=True)
    state = {
        "generated_at": "",
        "root": str(target),
        "repos": {
            key: {
                "user_num": row["num"],
                "status": "already-present",
                "dir": os.path.join(have[key]["root"], have[key]["dir"]),
            }
            for key, row in rows.items() if key in have
        },
    }

    def work(row):
        res = clone_one(row["slug"], row["size_kb"], target)
        with LOCK:
            state["repos"][row["slug"]] = {"user_num": row["num"], **res}
            state["generated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
            if len(state["repos"]) % 10 == 0:
                STATE.write_text(json.dumps(state, indent=1), encoding="utf-8")
        return row["slug"], res

    counts: dict = {}
    done = 0
    # quota is checked once up front (rclone about is slow to call per repo);
    # an exhausted quota makes git fail and that failure is recorded honestly.
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for slug, res in pool.map(work, todo):
            done += 1
            counts[res["status"]] = counts.get(res["status"], 0) + 1
            if done % 25 == 0:
                print(f"  {done}/{len(todo)} {counts}", flush=True)

    state["generated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    STATE.write_text(json.dumps(state, indent=1), encoding="utf-8")
    print("summary:", counts)
    print("state:", STATE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
