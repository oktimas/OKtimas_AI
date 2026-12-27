# -*- coding: utf-8 -*-
"""CAD-690 bundle pass — cloud storage par portable git bundles.

Kyun bundle?
  G:/S:/T:/... Google-Drive rclone mounts par git seedha kaam nahi karta
  (`S:/.../.git: Invalid argument` — FUSE mount rename/lock support nahi).
  Magar ek single-file `git bundle` FUSE par aaram se likha ja sakta hai, aur
  baad me `git clone <slug>.bundle <dir>` se poora repo wapas banta hai.

Ye pass kya karta hai (har missing repo ke liye)
  1. scratch (F: USB) par refs-only clone  (chhota: ~50KB-10MB)
  2. `git bundle create <cloud>\\<slug>.bundle --all`  (ek hi file)
  3. bundle verify + size check (jhoot nahi — fail par status failed)
  4. scratch delete

State : brain/data/cad690_bundles.json
Log   : docs/repo_queue_parts/cad690_bundles_<day>.log
PID   : brain/data/cad690_bundles.pid

Usage
  python scripts/cad690_bundle_pass.py --workers 4
  python scripts/cad690_bundle_pass.py --workers 1 --limit 5 --dry-run
"""
from __future__ import annotations

import argparse
import hashlib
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

STATE = os.path.join(HERE, "brain", "data", "cad690_bundles.json")
LOG_DIR = os.path.join(HERE, "docs", "repo_queue_parts")
PID_FILE = os.path.join(HERE, "brain", "data", "cad690_bundles.pid")

SCRATCH_CANDIDATES = [r"F:\_cad690_scratch", r"D:\_cad690_scratch",
                      r"C:\_cad690_scratch", r"G:\_cad690_scratch"]
CLOUD_LETTERS = "GHIJKLMNOPQRSTUVWXYZSTU"
MIN_SCRATCH_GB = 0.30
MIN_CLOUD_GB = 1.0

ENV = {"GIT_TERMINAL_PROMPT": "0", "GIT_ASKPASS": "echo",
       "GCM_INTERACTIVE": "never", "GIT_LFS_SKIP_SMUDGE": "1",
       "GIT_HTTP_LOW_SPEED_LIMIT": "1024", "GIT_HTTP_LOW_SPEED_TIME": "120"}

_LOCK = threading.Lock()
_PRINT = threading.Lock()


def say(msg: str) -> None:
    with _PRINT:
        print(msg, flush=True)


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def free_gb(path: str) -> float:
    try:
        return shutil.disk_usage(path).free / 2 ** 30
    except OSError:
        return 0.0


def scratch_root() -> str:
    for cand in SCRATCH_CANDIDATES:
        drive = os.path.splitdrive(cand)[0] + os.sep
        if os.path.isdir(drive) and free_gb(drive) >= MIN_SCRATCH_GB:
            try:
                os.makedirs(cand, exist_ok=True)
            except OSError:
                continue
            return cand
    return ""


def cloud_roots() -> list:
    """Writable cloud/other mounts jahan bundle rakhe ja sakte hain."""
    roots = []
    seen = set()
    for letter in CLOUD_LETTERS:
        drive = "%s:\\" % letter
        if drive.lower() in seen or not os.path.isdir(drive):
            continue
        seen.add(drive.lower())
        if free_gb(drive) < MIN_CLOUD_GB:
            continue
        target = os.path.join(drive, "OKTIMAS_BUNDLES")
        try:
            os.makedirs(target, exist_ok=True)
        except OSError:
            continue
        # writable test (FUSE mounts write failures defer; ek chhoti file try karo)
        probe = os.path.join(target, ".write_probe")
        try:
            with open(probe, "w", encoding="utf-8") as fh:
                fh.write("ok")
            os.remove(probe)
        except OSError:
            continue
        roots.append(target)
    return roots


def pick_cloud(roots, index: int) -> str:
    if not roots:
        return ""
    return roots[index % len(roots)]


def _run(cmd, timeout: int, cwd: str | None = None,
         space_drive: str | None = None) -> tuple:
    """(rc, output) — output file me (pipe deadlock nahi).

    space_drive diya ho to har second free space check hota hai; floor se neeche
    girte hi process tree kill (USB bharne se poora pass barbaad na ho).
    """
    fd, path = tempfile.mkstemp(prefix="cad690b", suffix=".log")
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
                if space_drive and free_gb(space_drive) < MIN_SCRATCH_GB:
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


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    try:
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()
    except OSError:
        return ""


def bundle_one(row, cloud_dir, scratch, timeout, retries=2,
               max_bundle_mb=25.0) -> dict:
    slug = row["slug"]
    out = {"n": row["n"], "slug": slug, "url": row["url"],
           "bundle_path": "", "checked_at": now_iso()}
    if not cloud_dir or not scratch:
        out.update({"status": "no_storage",
                    "message": "cloud/scratch root mojood nahi"})
        return out
    drive = os.path.splitdrive(scratch)[0] + os.sep
    if free_gb(drive) < MIN_SCRATCH_GB:
        out.update({"status": "no_storage",
                    "message": "scratch free %.2fGB < %.2fGB" % (free_gb(drive), MIN_SCRATCH_GB)})
        return out
    work = os.path.join(scratch, "%s-%d" % (slug, os.getpid()))
    bundle = os.path.join(cloud_dir, "%s.bundle" % slug)
    last_msg = ""
    for attempt in range(1, retries + 1):
        shutil.rmtree(work, ignore_errors=True)
        # NOTE: filter=blob:none wala partial bundle restore par fail hota hai
        # (verified 2026-12-16: 'remote did not send all necessary objects') —
        # is liye POORA shallow clone hota hai.
        code, text = _run(["git", "clone", "--depth", "1", "--single-branch",
                           "--no-tags", "--quiet", row["url"], work], timeout)
        if code != 0:
            last_msg = "clone rc=%d %s" % (code, (text.strip().splitlines() or [""])[-1][:150])
            low = text.lower()
            if "not found" in low or "does not exist" in low or "could not read" in low:
                shutil.rmtree(work, ignore_errors=True)
                out.update({"status": "dead_url", "message": last_msg})
                return out
            continue
        code, text = _run(["git", "-C", work, "bundle", "create", bundle,
                           "--all"], max(timeout, 900))
        if code != 0:
            last_msg = "bundle rc=%d %s" % (code, (text.strip().splitlines() or [""])[-1][:150])
            continue
        size = 0
        try:
            size = os.path.getsize(bundle)
        except OSError:
            size = 0
        if size < 512:
            last_msg = "bundle too small (%d bytes)" % size
            continue
        if size > max_bundle_mb * 2 ** 20:
            try:
                os.remove(bundle)
            except OSError:
                pass
            shutil.rmtree(work, ignore_errors=True)
            out.update({"status": "too_large", "size_bytes": size,
                        "message": "bundle %.1fMB > cap %.1fMB (cloud upload speed)"
                                   % (size / 2 ** 20, max_bundle_mb)})
            return out
        vcode, vtext = _run(["git", "bundle", "verify", bundle, "--quiet"], 300)
        if vcode != 0:
            last_msg = "verify rc=%d %s" % (vcode, (vtext.strip().splitlines() or [""])[-1][:120])
            continue
        out.update({"status": "bundled", "bundle_path": bundle,
                    "size_bytes": size, "sha256": sha256_of(bundle),
                    "attempts": attempt, "message": ""})
        shutil.rmtree(work, ignore_errors=True)
        return out
    shutil.rmtree(work, ignore_errors=True)
    out.update({"status": "failed", "message": last_msg[:300], "attempts": retries})
    return out


def load_state() -> dict:
    try:
        with open(STATE, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, json.JSONDecodeError):
        return {"updated": None, "repos": {}}


def save_state(state: dict) -> None:
    with _LOCK:
        state["updated"] = now_iso()
        os.makedirs(os.path.dirname(STATE), exist_ok=True)
        tmp = STATE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(state, fh, ensure_ascii=False, indent=0, sort_keys=True)
        os.replace(tmp, STATE)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="CAD-690 cloud bundle pass")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--max-hours", type=float, default=10.0)
    ap.add_argument("--retry-failed", action="store_true")
    ap.add_argument("--max-bundle-mb", type=float, default=25.0,
                    help="is se bara bundle cloud par nahi bhejta (slow upload)")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    scratch = scratch_root()
    clouds = cloud_roots()
    say("[bundle] scratch=%r clouds=%s" % (scratch, clouds))
    if not scratch or not clouds:
        say("[bundle] STOP: storage nahi mila (scratch=%r clouds=%d)"
            % (scratch, len(clouds)))
        return 2

    rows = eng.parse_list()
    state = load_state()
    entries = state.setdefault("repos", {})
    todo = []
    for row in rows:
        found = eng.classify(row["slug"])
        prev = entries.get(row["slug"]) or {}
        if found["status"] != "MISSING":
            continue                      # pehle se local clone hai — bundle ki zaroorat nahi
        if prev.get("status") == "bundled" and prev.get("bundle_path") \
                and os.path.exists(prev["bundle_path"]):
            continue
        if prev.get("status") == "dead_url":
            continue
        if prev.get("status") == "failed" and not args.retry_failed \
                and prev.get("attempts", 0) >= 2:
            continue
        todo.append(row)

    local_present = sum(1 for r in rows
                        if eng.classify(r['slug'])['status'] != 'MISSING')
    say("[bundle] rows=%d local_present=%d todo=%d free_scratch=%.2fGB"
        % (len(rows), local_present, len(todo),
           free_gb(os.path.splitdrive(scratch)[0] + os.sep)))
    if args.limit:
        todo = todo[:args.limit]
    if args.dry_run:
        for row in todo[:50]:
            say("  PLAN %3d %s" % (row["n"], row["slug"]))
        return 0
    if not todo:
        say("[bundle] nothing to do")
        return 0

    os.makedirs(LOG_DIR, exist_ok=True)
    day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    logf = open(os.path.join(LOG_DIR, "cad690_bundles_%s.log" % day), "a",
                encoding="utf-8")
    logf.write("\n== BUNDLE RUN %s todo=%d workers=%d ==\n"
               % (now_iso(), len(todo), args.workers))
    with open(PID_FILE, "w", encoding="utf-8") as fh:
        fh.write(str(os.getpid()))

    counts = {"bundled": 0, "failed": 0, "dead_url": 0, "no_storage": 0}
    done = 0
    deadline = time.time() + max(0.1, args.max_hours) * 3600
    queue = list(todo)
    running = {}
    idx = 0
    try:
        with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
            def submit_next():
                nonlocal idx
                if not queue:
                    return
                row = queue.pop(0)
                cloud = pick_cloud(clouds, idx)
                idx += 1
                fut = pool.submit(bundle_one, row, cloud, scratch, args.timeout,
                                  max_bundle_mb=args.max_bundle_mb)
                running[fut] = row

            for _ in range(max(1, args.workers)):
                submit_next()
            while running:
                wait_set, _ = concurrent_wait(list(running), timeout=60,
                                              return_when=FIRST_COMPLETED)
                for fut in wait_set:
                    row = running.pop(fut)
                    try:
                        entry = fut.result()
                    except Exception as exc:  # noqa: BLE001
                        entry = {"n": row["n"], "slug": row["slug"],
                                 "url": row["url"], "status": "failed",
                                 "message": "%s: %s" % (type(exc).__name__, exc)}
                    done += 1
                    entries[row["slug"]] = entry
                    counts[entry["status"]] = counts.get(entry["status"], 0) + 1
                    save_state(state)
                    if entry["status"] == "bundled":
                        say("[%d/%d] OK %-30s %.2fMB -> %s"
                            % (done, len(todo), row["slug"],
                               (entry.get("size_bytes") or 0) / 2 ** 20,
                               os.path.splitdrive(entry["bundle_path"])[0] + "\\"))
                    else:
                        say("[%d/%d] %s %s — %s"
                            % (done, len(todo), entry["status"].upper(),
                               row["slug"], str(entry.get("message"))[:110]))
                    logf.write("%d/%d %s %s %.2fMB %s\n"
                               % (done, len(todo), entry["status"].upper(),
                                  row["slug"],
                                  (entry.get("size_bytes") or 0) / 2 ** 20,
                                  entry.get("bundle_path", "")))
                    logf.flush()
                    submit_next()
                if time.time() > deadline:
                    say("[bundle] max-hours reached — stopping cleanly")
                    for fut in list(running):
                        fut.cancel()
                    break
    finally:
        logf.write("== SUMMARY %s ==\n" % counts)
        logf.close()
        try:
            os.remove(PID_FILE)
        except OSError:
            pass
    save_state(state)
    say("[bundle] done %s" % counts)
    return 0


if __name__ == "__main__":
    sys.exit(main())
