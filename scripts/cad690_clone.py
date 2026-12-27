# -*- coding: utf-8 -*-
"""CAD-690 clone driver — resumable, disk-safe, honest, parallel.

Hassan ka hukam: 690 me se jo bhi clone nahi hui, ek-ek kar ke SARI clone karo.
Time ki fikar nahi — magar drive bharna nahi, aur jhoot nahi.

Behaviour
  * har row ko HOMES me check karta hai; jo pehle se hai use SKIP (dobara clone nahi)
  * clone: --depth 1 --single-branch --filter=blob:limit=200k
      fallback 1: --depth 1 --single-branch (bina filter)
      fallback 2: --depth 1 --single-branch --filter=blob:none --no-checkout
                  (refs-only: pakka fail/timeout hone par, giant repos ke liye)
  * clone ke baad VERIFY: dir me files hain? nahi -> cleanup + FAILED (jhootha success nahi)
  * timeout pakka: subprocess tree ko taskkill /T /F se maarta hai, output temp FILE
    me jata hai (pipe deadlock ka masla khatam)
  * slow network guard: GIT_HTTP_LOW_SPEED_LIMIT/TIME — ruki hui transfer khud abort
  * disk guard: jis root par free < --min-free-gb, wahan naya clone nahi
  * state: brain/data/cad690_clone_state.json ; log: docs/repo_queue_parts/cad690_clone_<day>.log

Usage
  python scripts/cad690_clone.py                 # poora missing set, resumable
  python scripts/cad690_clone.py --limit 25 --workers 3
  python scripts/cad690_clone.py --dry-run       # plan only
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
from concurrent.futures import ThreadPoolExecutor, FIRST_COMPLETED
from concurrent.futures import wait as concurrent_wait
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from scripts import cad690_engine as eng  # noqa: E402

STATE = os.path.join(HERE, "brain", "data", "cad690_clone_state.json")
LOG_DIR = os.path.join(HERE, "docs", "repo_queue_parts")
DEFAULT_ROOTS = r"D:\OKTIMAS_REPOS;F:\OKTIMAS_REPOS"

ENV = {"GIT_TERMINAL_PROMPT": "0", "GIT_ASKPASS": "echo",
       "GCM_INTERACTIVE": "never", "GIT_LFS_SKIP_SMUDGE": "1",
       "GIT_HTTP_LOW_SPEED_LIMIT": "2048", "GIT_HTTP_LOW_SPEED_TIME": "90"}

DEAD_HINTS = ("repository not found", "not found", "does not exist",
              "remote: invalid username or password", "fatal: could not read")

_STATE_LOCK = threading.Lock()
_PRINT_LOCK = threading.Lock()


def say(msg: str) -> None:
    with _PRINT_LOCK:
        print(msg, flush=True)


def log_open():
    os.makedirs(LOG_DIR, exist_ok=True)
    day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    return open(os.path.join(LOG_DIR, "cad690_clone_%s.log" % day),
                "a", encoding="utf-8")


def load_state() -> dict:
    if os.path.isfile(STATE):
        try:
            with open(STATE, encoding="utf-8") as fh:
                return json.load(fh)
        except (OSError, json.JSONDecodeError):
            pass
    return {"updated": None, "repos": {}}


def save_state(state: dict) -> None:
    """Atomic save with retry — OneDrive/antivirus kabhi kabhi file lock karta hai
    (2026-12-19: PermissionError ne poora refs pass gira diya tha)."""
    with _STATE_LOCK:
        state["updated"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        os.makedirs(os.path.dirname(STATE), exist_ok=True)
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
        say("[clone] WARN: state save failed (%s) — run jari rahega" % last)


def dir_size(path: str) -> int:
    total = 0
    for dirpath, dirnames, filenames in os.walk(path):
        dirnames[:] = [d for d in dirnames if d != ".git"]
        for f in filenames:
            try:
                total += os.path.getsize(os.path.join(dirpath, f))
            except OSError:
                pass
    return total


def free_gb(root: str) -> float:
    try:
        return shutil.disk_usage(root).free / 2 ** 30
    except OSError:
        return 0.0


def pick_root(roots, floor_gb: float) -> str:
    best, best_free = "", -1.0
    for root in roots:
        drive = os.path.splitdrive(root)[0] + os.sep
        if not os.path.isdir(drive):
            continue          # USB nikal gaya / drive letter badal gaya
        free = free_gb(drive)
        if free >= floor_gb and free > best_free:
            best, best_free = root, free
    return best


def git_capable(root: str) -> bool:
    """Kya is root par git chal sakta hai? (FUSE/rclone mounts par nahi chalda)"""
    probe = os.path.join(root, ".oktimas_gitprobe")
    try:
        os.makedirs(probe, exist_ok=True)
        a = os.path.join(probe, "a.txt")
        b = os.path.join(probe, "b.txt")
        with open(a, "w", encoding="utf-8") as fh:
            fh.write("x")
        os.replace(a, b)          # rename/lock ops — FUSE par fail hota hai
        ok = os.path.isfile(b)
        shutil.rmtree(probe, ignore_errors=True)
        return ok
    except OSError:
        shutil.rmtree(probe, ignore_errors=True)
        return False


def all_roots(configured) -> list:
    """Configured roots + koi bhi doosri drive jo mojood ho (USB portable setup).

    Hassan (2026-12-10): F: USB hai — USB par clone karo, baad me utha kar le
    jayenge. Drive letter badal jaye to bhi kaam chalta rahe.
    """
    roots = [r for r in configured if r.strip()]
    for letter in "DEFGHIJKLMNOPQRSTUVWXYZ":
        cand = "%s:\\OKTIMAS_REPOS" % letter
        if not os.path.isdir("%s:\\" % letter):
            continue
        if cand not in roots:
            roots.append(cand)
    return roots


def write_manifest(state: dict, roots) -> list:
    """Har root par portable CSV manifest — USB utha kar le jane par record sath.

    Columns: n,slug,url,strategy,size_mb,files,license,path,cloned_at
    """
    written = []
    entries = state.get("repos") or {}
    for root in roots:
        if not os.path.isdir(root):
            continue
        rows = []
        for slug, e in sorted(entries.items(), key=lambda kv: kv[1].get("n") or 0):
            path = e.get("clone_path") or ""
            if not path or os.path.splitdrive(path)[0].lower() != \
                    os.path.splitdrive(root)[0].lower():
                continue
            if e.get("status") not in ("cloned", "refs-only"):
                continue
            rows.append((e.get("n"), slug, e.get("url", ""), e.get("strategy", ""),
                         round((e.get("size_bytes") or 0) / 2 ** 20, 2),
                         e.get("files", 0), e.get("license_spdx", ""),
                         path, e.get("checked_at", "")))
        out = os.path.join(root, "_CAD690_MANIFEST.csv")
        try:
            with open(out, "w", encoding="utf-8", newline="") as fh:
                fh.write("n,slug,url,strategy,size_mb,files,license,path,cloned_at\n")
                for row in rows:
                    fh.write(",".join('"%s"' % str(v).replace('"', "'")
                                      for v in row) + "\n")
            written.append((out, len(rows)))
        except OSError:
            continue
    return written


def _kill_tree(proc) -> None:
    """git + git-remote-https dono band — warna working tree adhoora reh jata hai."""
    try:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                       capture_output=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        try:
            proc.kill()
        except OSError:
            pass


def _run_attempt(cmd, timeout, env) -> tuple:
    """(returncode, output_text). Output FILE me — pipe deadlock nahi hota."""
    fd, out_path = tempfile.mkstemp(prefix="cad690git", suffix=".log")
    os.close(fd)
    try:
        with open(out_path, "w", encoding="utf-8", errors="replace") as sink:
            proc = subprocess.Popen(cmd, stdout=sink, stderr=subprocess.STDOUT,
                                    stdin=subprocess.DEVNULL, env=env,
                                    start_new_session=True)
            try:
                code = proc.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                _kill_tree(proc)
                try:
                    proc.wait(timeout=30)
                except subprocess.TimeoutExpired:
                    pass
                code = 124
        try:
            with open(out_path, encoding="utf-8", errors="replace") as fh:
                text = fh.read()[-1200:]
        except OSError:
            text = ""
        return code, text
    finally:
        try:
            os.remove(out_path)
        except OSError:
            pass


def default_branch(url: str, timeout: int = 30) -> str:
    """git ls-remote --symref se asli default branch (fast, 1 call)."""
    env = dict(os.environ)
    env.update(ENV)
    code, text = _run_attempt(["git", "ls-remote", "--symref", url, "HEAD"],
                              timeout, env)
    if code == 0:
        for line in text.splitlines():
            if line.startswith("ref:") and "refs/heads/" in line:
                return line.split("refs/heads/")[-1].strip().split()[0]
    return ""


def _work_dir(target: str) -> str:
    return "%s.part-%d" % (target, os.getpid())


def _promote(work: str, target: str) -> bool:
    """work dir ko target banao — pehle target hatao, phir rename (atomic-ish)."""
    if os.path.isdir(target):
        shutil.rmtree(target, ignore_errors=True)
    if os.path.isdir(target):
        return False
    try:
        os.replace(work, target)
        return True
    except OSError:
        try:
            shutil.move(work, target)
            return True
        except (OSError, shutil.Error):
            return False


def fetch_tarball(slug: str, target: str, timeout: int, branch: str = "") -> tuple:
    """(ok, strategy, message) — codeload tarball (working tree, no .git)."""
    import tarfile
    import urllib.request

    branches = [b for b in (branch, "main", "master") if b]
    seen, urls = set(), []
    for b in branches:
        if b in seen:
            continue
        seen.add(b)
        urls.append("https://codeload.github.com/%s/tar.gz/refs/heads/%s" % (slug, b))
    work = _work_dir(target)
    tmp = target + ".tar.gz"
    msgs = []
    for url in urls:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "OKTIMAS/1.0"})
            t0 = time.time()
            got = 0
            with urllib.request.urlopen(req, timeout=90) as resp, open(tmp, "wb") as fh:
                while True:
                    chunk = resp.read(1 << 20)
                    if not chunk:
                        break
                    fh.write(chunk)
                    got += len(chunk)
                    if got > 2 * 1024 ** 3:
                        raise RuntimeError("tarball > 2GB, skipping")
                    if time.time() - t0 > timeout:
                        raise TimeoutError("tarball download timeout")
            shutil.rmtree(work, ignore_errors=True)
            os.makedirs(work, exist_ok=True)
            with tarfile.open(tmp, "r:gz") as tf:
                members = []
                for m in tf.getmembers():
                    parts = m.name.split("/", 1)
                    if len(parts) < 2 or not parts[1]:
                        continue
                    m.name = parts[1]
                    members.append(m)
                if hasattr(tarfile, "data_filter"):
                    tf.extractall(work, members=members, filter="data")
                else:  # pragma: no cover - purana python
                    tf.extractall(work, members=members)
            if _promote(work, target):
                return True, "tarball", "%s (%.1fMB, %ds)" % (
                    url.rsplit("/", 1)[-1], got / 2 ** 20, time.time() - t0)
            msgs.append("promote-failed")
        except Exception as exc:  # noqa: BLE001
            msgs.append("%s: %s" % (url.rsplit("/", 1)[-1], exc))
        finally:
            try:
                os.remove(tmp)
            except OSError:
                pass
        shutil.rmtree(work, ignore_errors=True)
    return False, "failed", " | ".join(msgs)[-400:]


def git_clone(url: str, target: str, timeout: int, tarball_last: bool = True,
              only_refs: bool = False) -> tuple:
    """(ok, strategy, message) — git pehle (proven flags), tarball sirf last resort.

    Har attempt apni **unique work dir** me hota hai, success par hi target ban
    jata hai. Is se "destination path already exists" wali cascade khatam.
    """
    env = dict(os.environ)
    env.update(ENV)
    slug = url.split("github.com/")[-1].strip("/")
    msgs = []
    refs_cmd = ("refs-only", ["git", "clone", "--depth", "1", "--single-branch",
                              "--no-tags", "--filter=blob:none", "--no-checkout",
                              "--sparse", "--quiet"])
    if only_refs:
        attempts = [refs_cmd]
    else:
        attempts = [
        ("blobless", ["git", "clone", "--depth", "1", "--single-branch",
                      "--no-tags", "--filter=blob:none", "--quiet"]),
        ("shallow", ["git", "clone", "--depth", "1", "--single-branch",
                     "--no-tags", "--quiet"]),
        refs_cmd,
    ]
    for strategy, base_cmd in attempts:
        work = _work_dir(target)
        shutil.rmtree(work, ignore_errors=True)
        if os.path.isdir(work):
            work = work + "-%d" % int(time.time() % 100000)
        code, text = _run_attempt(base_cmd + [url, work], timeout, env)
        if code == 0 and os.path.isdir(work):
            if _promote(work, target):
                return True, strategy, strategy
            msgs.append("%s:promote-failed" % strategy)
        last = (text.strip().splitlines() or [""])[-1][:180]
        msgs.append("%s:%s" % ("timeout" if code == 124 else "rc=%d" % code, last))
        low = text.lower()
        shutil.rmtree(work, ignore_errors=True)
        if any(h in low for h in DEAD_HINTS) and "authentication" not in low:
            return False, "dead", last
    if tarball_last and not only_refs:
        branch = default_branch(url, min(timeout, 60))
        ok, strategy, msg = fetch_tarball(slug, target, min(timeout, 600), branch)
        if ok:
            return True, strategy, msg
        msgs.append("tarball:" + msg[-120:])
    return False, "failed", " | ".join(msgs)[-600:]


def clone_one(row, roots, floor_gb, timeout, tarball_last=True,
              only_refs=False) -> dict:
    root = pick_root(roots, floor_gb)
    if not root:
        return {"n": row["n"], "slug": row["slug"], "url": row["url"],
                "status": "space_blocked", "message": "no root with free space"}
    target = os.path.join(root, row["slug"])
    t0 = time.time()
    good, strategy, msg = git_clone(row["url"], target, timeout, tarball_last,
                                    only_refs)
    entry = {"n": row["n"], "slug": row["slug"], "url": row["url"],
             "clone_path": target, "strategy": strategy,
             "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
             "seconds": round(time.time() - t0, 1)}
    if good:
        files = eng._has_files(target)
        if not files and strategy == "refs-only" and \
                os.path.isdir(os.path.join(target, ".git")):
            entry.update({"status": "refs-only", "files": 0, "size_bytes": 0,
                          "license_spdx": "unknown", "license_file": "",
                          "message": "git refs cloned (no checkout) — working tree later"})
            return entry
        if not files:
            shutil.rmtree(target, ignore_errors=True)
            entry.update({"status": "failed", "message": "empty working tree"})
            return entry
        lic = eng.detect_license(target)
        entry.update({"status": "refs-only" if strategy == "refs-only" else "cloned",
                      "files": files, "size_bytes": dir_size(target),
                      "license_spdx": lic["spdx"], "license_file": lic["file"],
                      "message": msg})
        return entry
    entry.update({"status": "dead_url" if strategy == "dead" else "failed",
                  "message": msg})
    return entry


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="CAD-690 resumable clone driver")
    ap.add_argument("--limit", type=int, default=0, help="max repos this run (0=all)")
    ap.add_argument("--roots", default=DEFAULT_ROOTS)
    ap.add_argument("--min-free-gb", type=float, default=1.0)
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--retry-failed", action="store_true",
                    help="pichli run ke failed/timeout rows dobara try karo")
    ap.add_argument("--retry-dead", action="store_true",
                    help="dead_url rows bhi dobara try karo (default: skip)")
    ap.add_argument("--max-hours", type=float, default=10.0,
                    help="itne ghante baad khud ruk jao (detached run ke liye)")
    ap.add_argument("--no-tarball", action="store_true",
                    help="codeload tarball fallback band (sirf git)")
    ap.add_argument("--refs", action="store_true",
                    help="sirf refs-only pass (fast presence; working tree baad me)")
    ap.add_argument("--strict-roots", action="store_true",
                    help="sirf --roots wali jagah use karo (auto-detect band)")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    given = [r for r in args.roots.split(";") if r.strip()]
    roots = given if args.strict_roots else all_roots(given)
    say("[clone] roots: %s" % ", ".join(roots))
    for r in roots:
        if not os.path.isdir(r) and not args.dry_run:
            try:
                os.makedirs(r, exist_ok=True)
            except OSError:
                pass

    # purane run ke adhoore work dirs (*.part-<pid>) saaf karo — sirf apni pattern
    cleaned = 0
    if not args.dry_run:
        for r in roots:
            if not os.path.isdir(r):
                continue
            for name in os.listdir(r):
                if not name.endswith(tuple("0123456789")) or ".part-" not in name:
                    continue
                path = os.path.join(r, name)
                if not os.path.isdir(path):
                    continue
                try:
                    age_h = (time.time() - os.path.getmtime(path)) / 3600.0
                except OSError:
                    continue
                if age_h > 1.0:
                    shutil.rmtree(path, ignore_errors=True)
                    cleaned += 1
    if cleaned:
        say("[clone] stale partial dirs cleaned: %d" % cleaned)

    rows = eng.parse_list()
    state = load_state()
    entries = state.setdefault("repos", {})

    todo = []
    for row in rows:
        found = eng.classify(row["slug"], homes=eng.HOMES + roots)
        prev = entries.get(row["slug"]) or {}
        if found["status"] != "MISSING":
            st = {"CLONED": "cloned", "REFS_ONLY": "refs-only",
                  "SOURCE_NO_GIT": "source-no-git"}.get(found["status"], "cloned")
            if prev.get("status") != st or prev.get("clone_path") != found["path"]:
                entries[row["slug"]] = {
                    "n": row["n"], "slug": row["slug"], "url": row["url"],
                    "status": st, "clone_path": found["path"],
                    "files": found["files"], "preexisting": True,
                    "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
            continue
        # LIVE truth: state "cloned" ho ya na ho — disk par kuch usable nahi hai
        # to dobara clone karo (2026-12-19: parallel cleanup ne trees wipe kar diye).
        if prev.get("status") == "dead_url" and not args.retry_dead:
            continue
        if prev.get("status") in ("failed",) \
                and not args.retry_failed and prev.get("attempts", 0) >= 1:
            continue
        todo.append(row)

    present = sum(1 for r in rows
                  if eng.classify(r["slug"], homes=eng.HOMES + roots,
                                  use_cache=False)["status"] != "MISSING")
    say("[clone] rows=%d present=%d todo=%d free_D=%.2fGB free_F=%.2fGB workers=%d"
        % (len(rows), present, len(todo), free_gb("D:\\"), free_gb("F:\\"),
           args.workers))
    if args.limit:
        todo = todo[:args.limit]
    if args.dry_run:
        for row in todo:
            say("  PLAN %3d %s" % (row["n"], row["slug"]))
        save_state(state)
        return 0
    if not todo:
        say("[clone] nothing to do — all rows either present or previously attempted")
        save_state(state)
        return 0

    logf = log_open()
    logf.write("\n== CLONE RUN %s todo=%d workers=%d max_hours=%.1f ==\n"
               % (datetime.now(timezone.utc).isoformat(timespec="seconds"),
                  len(todo), args.workers, args.max_hours))
    counts = {"cloned": 0, "refs-only": 0, "failed": 0, "dead_url": 0,
              "space_blocked": 0}
    done = 0
    deadline = time.time() + max(0.1, args.max_hours) * 3600
    tarball_last = not args.no_tarball
    queue = list(todo)
    running = {}
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        def submit_next():
            if not queue:
                return
            row = queue.pop(0)
            fut = pool.submit(clone_one, row, roots, args.min_free_gb,
                              args.timeout, tarball_last, args.refs)
            running[fut] = row

        for _ in range(max(1, args.workers) * 2):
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
                prev_attempts = (entries.get(row["slug"]) or {}).get("attempts", 0)
                entry["attempts"] = prev_attempts + 1
                entries[row["slug"]] = entry
                counts[entry["status"]] = counts.get(entry["status"], 0) + 1
                save_state(state)
                if entry["status"] in ("cloned", "refs-only"):
                    say("[%d/%d] OK %-26s %-10s %.1fMB lic=%s free_D=%.2f F=%.2f"
                        % (done, len(todo), row["slug"], entry.get("strategy", ""),
                           (entry.get("size_bytes") or 0) / 2 ** 20,
                           entry.get("license_spdx", "-"),
                           free_gb("D:\\"), free_gb("F:\\")))
                else:
                    say("[%d/%d] %s %s — %s" % (done, len(todo),
                                                entry["status"].upper(), row["slug"],
                                                str(entry.get("message"))[:110]))
                logf.write("%d/%d %s %s %s %.1fMB %s\n"
                           % (done, len(todo), entry["status"].upper(), row["slug"],
                              entry.get("strategy", "-"),
                              (entry.get("size_bytes") or 0) / 2 ** 20,
                              str(entry.get("message"))[:200]))
                logf.flush()
                submit_next()
            if time.time() > deadline:
                say("[clone] max-hours reached — stopping cleanly (resumable)")
                logf.write("== MAX-HOURS STOP at %d/%d ==\n" % (done, len(todo)))
                for fut in list(running):
                    fut.cancel()
                break

    save_state(state)
    for mpath, mcount in write_manifest(state, roots):
        say("[clone] manifest: %s (%d rows)" % (mpath, mcount))
    logf.write("== SUMMARY %s free_D=%.2fGB free_F=%.2fGB ==\n"
               % (counts, free_gb("D:\\"), free_gb("F:\\")))
    logf.close()
    say("[clone] done %s" % counts)
    return 0


if __name__ == "__main__":
    sys.exit(main())
