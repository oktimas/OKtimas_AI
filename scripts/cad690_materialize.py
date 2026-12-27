# -*- coding: utf-8 -*-
"""CAD-690 materialize pass — refs-only clones ko asli working tree banata hai.

`--refs` pass ne 474 repos ko git refs ke sath land kiya (fast, chhota). Ab ye
pass un ke blobs download kar ke POORI working tree banata hai:

  git -C <clone> sparse-checkout disable   (agar sparse hai)
  git -C <clone> checkout -f -- .

Disk guard: free < --min-free-gb -> ruk jao (resumable).
State: brain/data/cad690_clone_state.json me status `cloned` update hota hai.
Log  : docs/repo_queue_parts/cad690_materialize_<day>.log

Usage
  python scripts/cad690_materialize.py --workers 3 --limit 20
  python scripts/cad690_materialize.py --roots D:\\OKTIMAS_REPOS --min-free-gb 1.5
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor
from concurrent.futures import wait as concurrent_wait
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from scripts import cad690_engine as eng  # noqa: E402

STATE = os.path.join(HERE, "brain", "data", "cad690_clone_state.json")
LOG_DIR = os.path.join(HERE, "docs", "repo_queue_parts")

ENV = {"GIT_TERMINAL_PROMPT": "0", "GIT_ASKPASS": "echo",
       "GCM_INTERACTIVE": "never", "GIT_LFS_SKIP_SMUDGE": "1",
       "GIT_HTTP_LOW_SPEED_LIMIT": "1024", "GIT_HTTP_LOW_SPEED_TIME": "150"}

_LOCK = threading.Lock()
_PRINT = threading.Lock()


def say(msg: str) -> None:
    with _PRINT:
        print(msg, flush=True)


def free_gb(path: str) -> float:
    try:
        return shutil.disk_usage(path).free / 2 ** 30
    except OSError:
        return 0.0


def _run(cmd, timeout: int, cwd: str | None = None, space_drive: str | None = None,
         floor_gb: float = 1.0) -> tuple:
    fd, path = tempfile.mkstemp(prefix="cad690m", suffix=".log")
    os.close(fd)
    env = dict(os.environ)
    env.update(ENV)
    try:
        with open(path, "w", encoding="utf-8", errors="replace") as sink:
            proc = subprocess.Popen(cmd, cwd=cwd, stdout=sink,
                                    stderr=subprocess.STDOUT,
                                    stdin=subprocess.DEVNULL, env=env,
                                    start_new_session=True)
            deadline = time.time() + timeout
            code = None
            while True:
                rc = proc.poll()
                if rc is not None:
                    code = rc
                    break
                if time.time() > deadline:
                    code = 124
                    break
                if space_drive and free_gb(space_drive) < floor_gb:
                    code = 125
                    break
                time.sleep(1)
            if code in (124, 125):
                try:
                    subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                                   capture_output=True, timeout=30)
                except (OSError, subprocess.SubprocessError):
                    try:
                        proc.kill()
                    except OSError:
                        pass
                try:
                    proc.wait(timeout=20)
                except subprocess.TimeoutExpired:
                    pass
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                return code, fh.read()[-800:]
        except OSError:
            return code, ""
    finally:
        try:
            os.remove(path)
        except OSError:
            pass


def load_state() -> dict:
    try:
        with open(STATE, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, json.JSONDecodeError):
        return {"updated": None, "repos": {}}


def save_state(state: dict) -> None:
    with _LOCK:
        state["updated"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        tmp = "%s.%d.tmp" % (STATE, os.getpid())
        payload = json.dumps(state, ensure_ascii=False, indent=0, sort_keys=True)
        last = None
        for attempt in range(6):
            try:
                with open(tmp, "w", encoding="utf-8") as fh:
                    fh.write(payload)
                os.replace(tmp, STATE)
                return
            except OSError as exc:
                last = exc
                time.sleep(0.8 * (attempt + 1))
        try:
            os.remove(tmp)
        except OSError:
            pass
        say("[materialize] WARN: state save failed (%s)" % last)


def materialize(entry: dict, timeout: int, floor_gb: float) -> dict:
    path = entry.get("clone_path") or ""
    slug = entry.get("slug", "")
    out = dict(entry)
    if not path or not os.path.isdir(os.path.join(path, ".git")):
        out.update({"status": "failed", "message": "no .git on disk"})
        return out
    drive = os.path.splitdrive(path)[0] + os.sep
    if free_gb(drive) < floor_gb:
        out.update({"status": "space_blocked", "message": "free < floor"})
        return out
    # --sparse --no-checkout clone me index khaali hota hai, is liye pehle
    # sparse-checkout disable (ye khud working tree materialize karta hai),
    # phir reset --hard HEAD (blobs lazily fetch hote hain).
    _run(["git", "-C", path, "sparse-checkout", "disable"], 300,
         space_drive=drive, floor_gb=floor_gb)
    code, text = _run(["git", "-C", path, "reset", "--hard", "HEAD"],
                      timeout, space_drive=drive, floor_gb=floor_gb)
    if code != 0:
        _run(["git", "-C", path, "checkout", "-f", "HEAD", "--", "."],
             timeout, space_drive=drive, floor_gb=floor_gb)
    files = eng._has_files(path)
    if code != 0 or not files:
        last = (text.strip().splitlines() or [""])[-1][:150]
        out.update({"status": "failed" if code != 0 else "refs-only",
                    "message": "checkout rc=%s %s" % (code, last)})
        return out
    lic = eng.detect_license(path)
    total = 0
    for dp, dn, fn in os.walk(path):
        dn[:] = [d for d in dn if d != ".git"]
        for f in fn:
            try:
                total += os.path.getsize(os.path.join(dp, f))
            except OSError:
                pass
    out.update({"status": "cloned", "materialized_at":
                datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "files": files, "size_bytes": total,
                "license_spdx": lic["spdx"], "license_file": lic["file"],
                "message": "materialized from refs-only"})
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="CAD-690 materialize pass")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--min-free-gb", type=float, default=1.5)
    ap.add_argument("--max-hours", type=float, default=6.0)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    state = load_state()
    entries = state.get("repos") or {}
    changed = []
    todo = []
    # LIVE scan — state par bharosa nahi (2026-12-19: disk cleanup ke baad state
    # purani ho gayi thi). Har row ko disk par classify karo; sirf REFS_ONLY
    # (git + .git/HEAD, working tree khaali) materialize ho sakta hai.
    for row in eng.parse_list():
        slug = row["slug"]
        e = entries.get(slug) or {"n": row["n"], "slug": slug,
                                  "url": row["url"]}
        found = eng.classify(slug, use_cache=False)
        if found["status"] == "MISSING":
            # broken shell (git dir bina HEAD ya khaali dir) — driver dobara clone kare
            path = ""
            for home in eng.HOMES:
                cand = os.path.join(home, slug)
                if os.path.isdir(cand):
                    path = cand
                    break
            if path and e.get("status") != "failed":
                e.update({"status": "failed", "clone_path": path,
                          "message": "broken shell (no usable tree) — re-clone"})
                entries[slug] = e
                changed.append(slug)
            continue
        if found["status"] != "REFS_ONLY":
            continue
        path = found["path"]
        if free_gb(os.path.splitdrive(path)[0] + os.sep) < args.min_free_gb:
            continue
        e.update({"clone_path": path, "status": "refs-only"})
        entries[slug] = e
        todo.append(slug)
    if changed:
        save_state(state)
        say("[materialize] broken shells marked for re-clone: %d" % len(changed))
    say("[materialize] refs-only candidates=%d free_C=%.2f free_D=%.2f free_F=%.2f"
        % (len(todo), free_gb("C:\\"), free_gb("D:\\"), free_gb("F:\\")))
    if args.limit:
        todo = todo[:args.limit]
    if args.dry_run:
        for slug in todo[:40]:
            say("  PLAN %s" % slug)
        return 0
    if not todo:
        say("[materialize] kuch nahi karna")
        return 0

    os.makedirs(LOG_DIR, exist_ok=True)
    day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    logf = open(os.path.join(LOG_DIR, "cad690_materialize_%s.log" % day), "a",
                encoding="utf-8")
    logf.write("\n== MATERIALIZE RUN %s todo=%d ==\n"
               % (datetime.now(timezone.utc).isoformat(timespec="seconds"), len(todo)))
    counts = {"cloned": 0, "failed": 0, "refs-only": 0, "space_blocked": 0}
    done = 0
    deadline = time.time() + max(0.1, args.max_hours) * 3600
    queue = list(todo)
    running = {}
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        def submit_next():
            if not queue:
                return
            slug = queue.pop(0)
            entry = entries[slug]
            fut = pool.submit(materialize, entry, args.timeout, args.min_free_gb)
            running[fut] = slug

        for _ in range(max(1, args.workers)):
            submit_next()
        while running:
            wait_set, _ = concurrent_wait(list(running), timeout=60,
                                          return_when=FIRST_COMPLETED)
            for fut in wait_set:
                slug = running.pop(fut)
                try:
                    entry = fut.result()
                except Exception as exc:  # noqa: BLE001
                    entry = dict(entries[slug])
                    entry.update({"status": "failed",
                                  "message": "%s: %s" % (type(exc).__name__, exc)})
                done += 1
                entries[slug] = entry
                counts[entry["status"]] = counts.get(entry["status"], 0) + 1
                save_state(state)
                say("[%d/%d] %-10s %-30s files=%s free_D=%.2f"
                    % (done, len(todo), entry["status"], slug,
                       entry.get("files"), free_gb("D:\\")))
                logf.write("%d/%d %s %s files=%s %s\n"
                           % (done, len(todo), entry["status"], slug,
                              entry.get("files"), str(entry.get("message"))[:140]))
                logf.flush()
                submit_next()
            if time.time() > deadline:
                say("[materialize] max-hours reached — stopping cleanly")
                for f in list(running):
                    f.cancel()
                break
    logf.write("== SUMMARY %s ==\n" % counts)
    logf.close()
    save_state(state)
    say("[materialize] done %s" % counts)
    return 0


if __name__ == "__main__":
    sys.exit(main())
