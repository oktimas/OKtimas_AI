#!/usr/bin/env python3
"""Clone Hassan's 2026-12-19 list (500 repos) into the 15 GB storages (K:/L:).

Design (why partial clones):
  Full clones of 500 repos (n8n, dify, tidb, doris, airbyte, kubeflow, ...) need
  60-100 GB. K: and L: have ~14 GB each free. So every repo is cloned as a
  *blobless* partial clone:

      git clone --depth 1 --filter=blob:none --no-checkout --single-branch

  That keeps commits + trees (git-valid, `git log` / `git ls-tree` work) and
  fetches file contents on demand from GitHub. `materialize()` below turns any
  repo into a full working tree when the integration actually needs the files.

State: repo_sync/state/hassan500_clone_state.json (resumable, never redoes work).

    python scripts/hassan500_clone.py --limit 5        # smoke test
    python scripts/hassan500_clone.py                  # all remaining
    python scripts/hassan500_clone.py --materialize morluto/rea
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIST = ROOT / "repo_sync" / "targets" / "hassan_500_2026-12-19.txt"
STATE = ROOT / "repo_sync" / "state" / "hassan500_clone_state.json"
CLONE_ROOTS = [Path("K:/OKTIMAS_500"), Path("L:/OKTIMAS_500")]
RE_URL = re.compile(r"github\.com[/:]([^/\s]+)/([^/\s#?]+)", re.I)
LOCK = threading.Lock()
GIT = "git"


def load_state() -> dict:
    try:
        return json.loads(STATE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"repos": {}, "updated": None}


def save_state(state: dict) -> None:
    state["updated"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    STATE.parent.mkdir(parents=True, exist_ok=True)
    tmp = STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, STATE)


def read_list() -> list[str]:
    out, seen = [], set()
    for line in LIST.read_text(encoding="utf-8").splitlines():
        m = RE_URL.search(line.strip())
        if not m:
            continue
        slug = f"{m.group(1)}/{m.group(2)}".replace(".git", "")
        if slug.lower() not in seen:
            seen.add(slug.lower())
            out.append(slug)
    return out


def dir_name(slug: str) -> str:
    owner, name = slug.split("/", 1)
    return f"{owner}__{name}"


def pick_root(slug: str) -> Path:
    """Stable split across K: and L: (deterministic, no rebalancing churn)."""
    h = sum(slug.lower().encode()) % len(CLONE_ROOTS)
    return CLONE_ROOTS[h]


def du(path: Path) -> int:
    total = 0
    for dirpath, _dirnames, filenames in os.walk(path):
        for f in filenames:
            try:
                total += (Path(dirpath) / f).stat().st_size
            except OSError:
                pass
    return total


def _git_env() -> dict:
    """Windows git hangs on an invisible credential prompt; make that impossible.

    Measured 2026-12-19: with a credential helper armed, `git clone` on a 290 KB
    public repo stalled until the 420 s timeout. With these settings the same
    clone finishes in ~4 s. HTTP/1.1 also avoids stalls on this network.
    """
    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["GCM_INTERACTIVE"] = "never"
    env["GIT_ASKPASS"] = "echo"
    return env


GIT_SAFE = ["-c", "credential.helper=", "-c", "http.version=HTTP/1.1"]


def git(args: list[str], cwd: Path | None = None, timeout: int = 300) -> tuple[int, str]:
    try:
        p = subprocess.run(
            [GIT] + GIT_SAFE + args,
            cwd=str(cwd) if cwd else None,
            capture_output=True,
            text=True,
            timeout=timeout,
            errors="replace",
            env=_git_env(),
        )
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except subprocess.TimeoutExpired:
        return 124, f"timeout after {timeout}s"
    except OSError as exc:
        return 127, str(exc)


def clone_one(slug: str, timeout: int) -> dict:
    root = pick_root(slug)
    root.mkdir(parents=True, exist_ok=True)
    dest = root / dir_name(slug)
    url = f"https://github.com/{slug}.git"
    started = time.time()

    if (dest / ".git").exists():
        rc, head = git(["rev-parse", "HEAD"], cwd=dest, timeout=60)
        return {
            "status": "ok",
            "root": str(root),
            "dir": str(dest),
            "branch": None,
            "commit": head.strip() if rc == 0 else None,
            "bytes": du(dest),
            "seconds": 0.0,
            "note": "already cloned",
        }

    cmd = ["clone", "--depth", "1", "--filter=blob:none", "--no-checkout",
           "--single-branch", "--quiet", url, str(dest)]
    rc, out = git(cmd, timeout=timeout)
    if rc != 0:
        # clean partial dir so a retry starts fresh
        if dest.exists():
            for dirpath, dirnames, filenames in os.walk(dest, topdown=False):
                for f in filenames:
                    try:
                        (Path(dirpath) / f).unlink()
                    except OSError:
                        pass
                for d in dirnames:
                    try:
                        (Path(dirpath) / d).rmdir()
                    except OSError:
                        pass
            try:
                dest.rmdir()
            except OSError:
                pass
        return {
            "status": "failed",
            "root": str(root),
            "dir": str(dest),
            "error": out.strip()[-500:],
            "rc": rc,
            "seconds": round(time.time() - started, 1),
        }

    rc_b, branch = git(["rev-parse", "--abbrev-ref", "HEAD"], cwd=dest, timeout=60)
    rc_c, commit = git(["rev-parse", "HEAD"], cwd=dest, timeout=60)
    return {
        "status": "ok",
        "root": str(root),
        "dir": str(dest),
        "branch": branch.strip() if rc_b == 0 else None,
        "commit": commit.strip() if rc_c == 0 else None,
        "bytes": du(dest),
        "seconds": round(time.time() - started, 1),
        "mode": "blobless-depth1",
    }


def materialize(slug: str) -> int:
    """Turn a blobless clone into a full working tree (fetches blobs)."""
    state = load_state()
    rec = state["repos"].get(slug)
    if not rec or rec.get("status") != "ok":
        print(f"[materialize] {slug}: not cloned yet")
        return 1
    dest = Path(rec["dir"])
    rc, out = git(["checkout", "--", "."], cwd=dest, timeout=1800)
    print(f"[materialize] {slug} rc={rc} bytes={du(dest)}")
    if rc != 0:
        print(out[-800:])
        return rc
    rec["materialized"] = True
    rec["bytes"] = du(dest)
    with LOCK:
        state["repos"][slug] = rec
        save_state(state)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0, help="only first N pending repos")
    ap.add_argument("--timeout", type=int, default=180, help="per-repo clone timeout (s)")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--skip-failed", action="store_true",
                    help="do not retry repos marked failed in an earlier run")
    ap.add_argument("--materialize", metavar="SLUG")
    args = ap.parse_args()

    if args.materialize:
        return materialize(args.materialize)

    state = load_state()
    state.setdefault("repos", {})
    slugs = read_list()

    pending = []
    for slug in slugs:
        rec = state["repos"].get(slug)
        if rec and rec.get("status") == "ok":
            continue
        if rec and rec.get("status") == "failed" and args.skip_failed:
            continue
        pending.append(slug)
    if args.limit:
        pending = pending[: args.limit]

    print(f"[clone] list={len(slugs)} pending={len(pending)} workers={args.workers}")
    if not pending:
        return 0

    done = failed = 0
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(clone_one, s, args.timeout): s for s in pending}
        for fut in as_completed(futures):
            slug = futures[fut]
            try:
                rec = fut.result()
            except Exception as exc:  # noqa: BLE001 - never lose the run
                rec = {"status": "failed", "error": f"{type(exc).__name__}: {exc}"}
            rec["at"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
            with LOCK:
                state["repos"][slug] = rec
                if rec["status"] == "ok":
                    done += 1
                else:
                    failed += 1
                if (done + failed) % 10 == 0:
                    save_state(state)
                tag = "OK  " if rec["status"] == "ok" else "FAIL"
                mb = rec.get("bytes", 0) / (1024 * 1024)
                print(f"[clone] {tag} {slug} {mb:.1f}MB {rec.get('seconds', 0)}s "
                      f"({done + failed}/{len(pending)})", flush=True)
    save_state(state)

    ok_total = sum(1 for r in state["repos"].values() if r.get("status") == "ok")
    fail_total = sum(1 for r in state["repos"].values() if r.get("status") == "failed")
    total_bytes = sum(r.get("bytes", 0) for r in state["repos"].values() if r.get("status") == "ok")
    print(f"[clone] run done ok={done} failed={failed} in {time.time() - t0:.1f}s")
    print(f"[clone] state: ok={ok_total} failed={fail_total} "
          f"total={total_bytes / (1024 ** 3):.2f}GB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
