# -*- coding: utf-8 -*-
"""Clone Hassan's 2026-12-24 list (500 repos) into OKTIMAS storage — on T:.

Rules (updated 2026-12-23, Hassan's order: "jo karna hai T: mein karna"):
  * destination is the 1 TB drive: T:/OKTIMAS_REPOS_500_1224 (dedicated dir)
  * full shallow clone `--depth 1 --single-branch --no-tags` (complete working
    tree so integration can read real source/licence files)
  * disk guard: never start a clone when free space < 1.5 GB
  * resumable: state file remembers every repo; already-cloned is skipped
  * credentials never requested (GIT_TERMINAL_PROMPT=0, GIT_ASKPASS=echo)
  * failed clones leave no half directory behind
  * multi-home check: existing clones on any known drive / old inventory count

State:
  repo_sync/state/clone_500_1224_state.json
Log:
  docs/repo_queue_parts/clone_500_1224_2026-12-24.log

Usage:
  python scripts/clone_500_1224.py --dry-run
  python scripts/clone_500_1224.py --limit 2
  python scripts/clone_500_1224.py --workers 4
  python scripts/clone_500_1224.py --retry-failed
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_500_1224.txt"
STATE_FILE = ROOT / "repo_sync" / "state" / "clone_500_1224_state.json"
LOG_FILE = ROOT / "docs" / "repo_queue_parts" / "clone_500_1224_2026-12-24.log"
INVENTORY = ROOT / "repo_sync" / "state" / "disk_inventory.json"

GIT = shutil.which("git") or r"C:\Program Files\Git\cmd\git.exe"
GIT_SAFE = ["-c", "credential.helper=", "-c", "http.version=HTTP/1.1",
            "-c", "core.longpaths=true", "-c", "core.autocrlf=false"]
MIN_FREE = 1500 * 1024 * 1024
DEFAULT_BUDGET = 900 * 1024 ** 3

# Hassan's order (2026-12-23): all work on the 1 TB T: drive.
TARGET_DRIVES = ["T"]
DEST_DIRNAME = "OKTIMAS_REPOS_500_1224"
EXTRA_CLONE_DIRS = ["OKTIMAS_REPOS", "OKTIMAS_REPOS_500D18", "OKTIMAS_REPOS_650P",
                    "OKTIMAS_REPOS_210_SRC", "OKTIMAS_REPOS_SEC1000",
                    "OKTIMAS_500", "OKTIMAS_CLONES", "OKTIMAS_REPOS_500_1224"]

_LOCK = threading.Lock()


def log(msg: str) -> None:
    line = "[%s] %s" % (datetime.now().strftime("%H:%M:%S"), msg)
    print(line, flush=True)
    try:
        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(LOG_FILE, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    except OSError:
        pass


def parse_list(path: Path) -> list[tuple[int, str]]:
    rows: list[tuple[int, str]] = []
    seen: set[str] = set()
    for line in path.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("|")
        if len(parts) < 2 or not parts[0].strip().isdigit():
            continue
        num = int(parts[0].strip())
        slug = parts[1].strip()
        if "/" not in slug or slug.lower() in seen:
            continue
        seen.add(slug.lower())
        rows.append((num, slug))
    return rows


def load_state() -> dict:
    try:
        data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            data.setdefault("repos", {})
            return data
    except Exception:
        pass
    return {"repos": {}, "started": datetime.now().isoformat(timespec="seconds")}


def save_state(state: dict) -> None:
    state["updated"] = datetime.now().isoformat(timespec="seconds")
    try:
        STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
        tmp = STATE_FILE.with_suffix(".tmp")
        tmp.write_text(json.dumps(state, indent=1, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, STATE_FILE)
    except OSError as exc:
        log("WARN state save failed: %s" % exc)


def dir_name(slug: str) -> str:
    owner, name = slug.split("/", 1)
    return "%s__%s" % (owner, name)


def drive_free(path: str) -> int:
    try:
        return shutil.disk_usage(path).free
    except OSError:
        return 0


def is_cloned(path: str) -> bool:
    try:
        if not os.path.isdir(path):
            return False
        if os.path.isdir(os.path.join(path, ".git")):
            return True
        # blobless/no-checkout or plain source dir: non-empty counts
        with os.scandir(path) as it:
            return any(True for _ in it)
    except OSError:
        return False


def build_existing_index(slugs: list[str]) -> dict[str, str]:
    """slug.lower() -> existing clone path (fast, shallow)."""
    want = {s.lower() for s in slugs}
    found: dict[str, str] = {}
    # 1. old inventory (verified on disk)
    try:
        inv = json.loads(INVENTORY.read_text(encoding="utf-8"))
        for key, rec in (inv.get("by_slug") or {}).items():
            k = str(key).lower()
            if k in want and isinstance(rec, dict):
                p = os.path.join(str(rec.get("root") or ""), str(rec.get("dir") or ""))
                if is_cloned(p):
                    found[k] = p
    except Exception:
        pass
    # 2. live directory scan of known roots
    import glob as _glob
    extra_dirs = list(EXTRA_CLONE_DIRS)
    for _d in TARGET_DRIVES:
        try:
            for _p in _glob.glob("%s:/OKTIMAS_REPOS*" % _d):
                _nm = os.path.basename(_p)
                if _nm not in extra_dirs:
                    extra_dirs.append(_nm)
        except Exception:
            pass
    for d in TARGET_DRIVES:
        for sub in [DEST_DIRNAME] + extra_dirs:
            root = "%s:/%s" % (d, sub)
            try:
                if not os.path.isdir(root):
                    continue
                with os.scandir(root) as it:
                    for e in it:
                        if not e.is_dir():
                            continue
                        nm = e.name
                        if "__" in nm:
                            a, b = nm.split("__", 1)
                            key = (a + "/" + b).lower()
                            if key in want and key not in found:
                                if is_cloned(os.path.join(root, nm)):
                                    found[key] = os.path.join(root, nm)
            except OSError:
                continue
    return found


def _git_env() -> dict:
    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["GIT_ASKPASS"] = "echo"
    env["GCM_INTERACTIVE"] = "never"
    env["GIT_LFS_SKIP_SMUDGE"] = "1"
    return env


def kill_tree(pid: int) -> None:
    try:
        subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"],
                       capture_output=True, timeout=20)
    except Exception:
        pass


def rmtree_retry(path: str) -> None:
    for _ in range(3):
        try:
            if os.path.isdir(path):
                shutil.rmtree(path, ignore_errors=True)
            if not os.path.exists(path):
                return
        except Exception:
            pass
        time.sleep(0.5)


def clone_one(slug: str, dest: str, timeout: int = 150) -> dict:
    target = os.path.join(dest, dir_name(slug))
    if is_cloned(target):
        return {"status": "existing", "dest": target, "seconds": 0.0}
    if os.path.exists(target):
        rmtree_retry(target)
    cmd = [GIT] + GIT_SAFE + [
        "clone", "--depth", "1", "--single-branch", "--no-tags", "--quiet",
        "--no-recurse-submodules",
        "https://github.com/%s.git" % slug, target,
    ]
    started = time.time()
    proc = None
    try:
        proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                text=True, encoding="utf-8", errors="replace",
                                env=_git_env())
        try:
            _out, err = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            kill_tree(proc.pid)
            rmtree_retry(target)
            return {"status": "timeout", "dest": dest,
                    "seconds": round(time.time() - started, 1),
                    "error": "timeout after %ss" % timeout}
        if proc.returncode != 0:
            rmtree_retry(target)
            tail = ((err or "").strip().splitlines() or ["git error"])
            return {"status": "failed", "dest": dest,
                    "seconds": round(time.time() - started, 1),
                    "error": tail[-1][:180]}
        if not os.path.isdir(os.path.join(target, ".git")):
            rmtree_retry(target)
            return {"status": "failed", "dest": dest,
                    "seconds": round(time.time() - started, 1),
                    "error": "no .git after clone"}
        head = ""
        try:
            r = subprocess.run([GIT] + GIT_SAFE + ["rev-parse", "--short", "HEAD"],
                               cwd=target, capture_output=True, text=True,
                               timeout=30, env=_git_env())
            head = (r.stdout or "").strip()[:12]
        except Exception:
            pass
        return {"status": "cloned", "dest": target, "head": head,
                "seconds": round(time.time() - started, 1)}
    except OSError as exc:
        rmtree_retry(target)
        return {"status": "error", "dest": dest,
                "seconds": round(time.time() - started, 1),
                "error": str(exc)[:180]}


def pick_chunk_drive(free_cache: dict[str, int], budget_left: int):
    """Pick the chunk drive with most free space (>= MIN_FREE and > budget margin)."""
    best = None
    for d in TARGET_DRIVES:
        root = "%s:/" % d
        try:
            if not os.path.isdir(root):
                continue
            fr = drive_free(root)
        except OSError:
            continue
        free_cache[d] = fr
        if fr > MIN_FREE and best is None:
            best = d
        elif fr > MIN_FREE and free_cache.get(best + ":root", 0) < fr:
            best = d
        free_cache[best + ":root" if best else "noop"] = fr
    if not best:
        return None
    # if the chosen drive cannot even hold a small clone chunk, try next best
    if free_cache.get(best + ":root", 0) - MIN_FREE < 5 * 1024 * 1024:
        return None
    return best


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Clone the 2026-12-24 500-list")
    ap.add_argument("--list", default=str(LIST_FILE))
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--budget-gb", type=float, default=900.0)
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--retry-failed", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    rows = parse_list(Path(args.list))
    if not rows:
        print("no rows parsed from", args.list)
        return 2
    state = load_state()
    repos = state["repos"]
    budget = args.budget_gb * 1e9

    existing = build_existing_index([s for _n, s in rows])
    log("list rows=%d existing_found=%d state=%d" % (len(rows), len(existing), len(repos)))

    todo = []
    for num, slug in rows:
        key = slug.lower()
        rec = repos.get(key) or {}
        prev_path = rec.get("dest") or existing.get(key)
        if rec.get("status") == "cloned" and prev_path and is_cloned(prev_path):
            continue
        if key in existing:
            repos[key] = {"status": "existing", "dest": existing[key], "num": num,
                          "at": datetime.now().isoformat(timespec="seconds")}
            continue
        if rec.get("status") in ("failed", "timeout", "error") and not args.retry_failed:
            # remember but don't retry unless asked
            if not args.dry_run:
                repos.setdefault(key, {"num": num})
            continue
        todo.append((num, slug))

    if args.limit:
        todo = todo[: args.limit]
    log("todo=%d (existing=%d already_cloned=%d)"
        % (len(todo), len(existing),
           sum(1 for r in repos.values() if r.get("status") == "cloned")))
    if args.dry_run:
        for num, slug in todo[:25]:
            print("  %3d %s" % (num, slug))
        if len(todo) > 25:
            print("  ... %d more" % (len(todo) - 25))
        return 0
    if not todo:
        log("nothing to do")
        save_state(state)
        return 0

    # measure start free space on candidate chunk drives
    start_free = {}
    for d in TARGET_DRIVES:
        root = "%s:/" % d
        if os.path.isdir(root):
            start_free[d] = drive_free(root)
    point = [0]  # 0 = chunk drive chosen at start (single chunk per batch)
    chunk = None
    for d in TARGET_DRIVES:
        if start_free.get(d, 0) > MIN_FREE:
            chunk = d
            break
    if chunk is None:
        print("STOP: no drive with free space")
        return 1
    chunk_root = "%s:/%s" % (chunk, DEST_DIRNAME)
    os.makedirs(chunk_root, exist_ok=True)
    log("chunk=%s free=%.2fGB budget=%.1fGB dest=%s"
        % (chunk, start_free[chunk] / 1e9, args.budget_gb, chunk_root))

    def used_bytes() -> int:
        total = 0
        for d, fr0 in start_free.items():
            root = "%s:/" % d
            if os.path.isdir(root):
                try:
                    fr = drive_free(root)
                except OSError:
                    continue
                if fr0 - fr > 0:
                    total += fr0 - fr
        return total

    state["budget_gb"] = args.budget_gb
    state["chunk"] = chunk
    state["updated"] = datetime.now().isoformat(timespec="seconds")
    leftover = 0

    def run_one(num: int, slug: str):
        res = clone_one(slug, chunk_root, timeout=args.timeout)
        return num, slug, res

    pending = list(todo)
    running = {}
    done = 0
    ok = 0
    fail = 0
    stopped_budget = False
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as ex:
        while pending or running:
            while pending and len(running) < max(1, args.workers):
                if used_bytes() >= budget:
                    leftover = len(pending) + len(running)
                    pending = []
                    stopped_budget = True
                    break
                num, slug = pending.pop(0)
                fut = ex.submit(run_one, num, slug)
                running[fut] = (num, slug)
            if not running:
                break
            finished, _ = wait(list(running), return_when=FIRST_COMPLETED)
            for fut in finished:
                num, slug = running.pop(fut)
                try:
                    _n, _s, res = fut.result()
                except Exception as exc:  # noqa: BLE001
                    res = {"status": "error", "error": "%s: %s" % (type(exc).__name__, exc)}
                res["num"] = num
                res["at"] = datetime.now().isoformat(timespec="seconds")
                repos[slug.lower()] = res
                done += 1
                if res.get("status") in ("cloned", "existing"):
                    ok += 1
                else:
                    fail += 1
                with _LOCK:
                    save_state(state)
                log("[%3d/%3d] %-58s %-8s %ss %s"
                    % (done, len(todo), slug, res.get("status"),
                       res.get("seconds", 0), res.get("error", "")))

    # summary counts
    counts: dict[str, int] = {}
    for r in repos.values():
        st = r.get("status", "unknown")
        counts[st] = counts.get(st, 0) + 1
    state["counts"] = counts
    save_state(state)
    log("DONE ok=%d fail=%d leftover_after_budget=%d counts=%s"
        % (ok, fail, leftover, counts))
    if stopped_budget and leftover:
        log("CHUNK_BUDGET_USED: %d repos pending for next chunk" % leftover)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
