# -*- coding: utf-8 -*-
"""Clone the 1000-list clone-pending repos onto the USB drive (E:), safely.

Hassan's rule (2026-12-19): C: and D: must NOT get new data; the 15 GB cloud
drives are FUSE-rclone mounts that keep vanishing and are slower than the USB;
so the USB drive E: is the storage target.

Why not `integrate_repo.py --worklist` directly:
  * its clone() has a 90 s timeout — a USB clone takes minutes even for a small
    repo (measured: Nashpy 6.9 MB / 280 files = 184 s);
  * the first pending repo is odoo/odoo (~30k files) — one huge repo would block
    the whole queue for hours on the USB.

Strategy (two-phase, probe first):
  1. `git clone --depth 1 --single-branch --filter=blob:none --no-checkout`
     downloads only commit+trees (tiny even for big repos).
  2. `git ls-tree -r --name-only HEAD` counts files.
  3. If file count <= --max-files (default 3000): checkout the working tree
     (`git checkout -f HEAD`, blobs fetched lazily) -> verified clone.
  4. Else: remove the probe, record as deferred (big repo, later pass).
  5. After a verified clone: `integrate_repo.integrate(slug, do_clone=False)` scans
     the tree, writes the card and updates the queue (registry path unchanged).

Guards
  * never writes to C: or D: (logs -> E:\\oktimas_clone_1000_usb.log, state ->
    brain/data/clone_1000_usb_state.json — tiny JSON in the project's registry);
  * stops when E: free < --floor-gb (default 1.5);
  * resumable: done/deferred/failed state, skips repos already on disk anywhere.

Usage
  python scripts/clone_1000_to_usb.py --status
  python scripts/clone_1000_to_usb.py --max-files 3000
  python scripts/clone_1000_to_usb.py --retry-deferred
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

PENDING = os.path.join(ROOT, "docs", "repo_queue_parts",
                       "worklist_user_1000_clone_pending_2026-12-16.txt")
PRIMARY_ROOT = r"E:\OKTIMAS_REPOS"
# where a clone may already exist (other sessions clone on these too)
SEARCH_ROOTS = [r"E:\OKTIMAS_REPOS", r"E:\OKTIMAS_REPOS_500D19",
                r"E:\OKTIMAS_REPOS_SEC1000", r"E:\OKTIMAS_REPOS_650E",
                r"D:\OKTIMAS_REPOS_META", r"D:\OKTIMAS_REPOS"]
STATE = os.path.join(ROOT, "brain", "data", "clone_1000_usb_state.json")
LOG = r"E:\oktimas_clone_1000_usb.log"


def log(msg: str) -> None:
    line = "%s  %s" % (time.strftime("%Y-%m-%d %H:%M:%S"), msg)
    print(line, flush=True)
    try:
        with open(LOG, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    except OSError:
        pass


def free_gb(path: str) -> float:
    try:
        return shutil.disk_usage(path).free / (1024 ** 3)
    except OSError:
        return 0.0


def pending_slugs() -> list:
    out = []
    with open(PENDING, encoding="utf-8") as fh:
        for line in fh:
            s = line.strip()
            if s and not s.startswith("#") and "/" in s:
                out.append(s)
    return out


def dirname_for(slug: str) -> str:
    owner, _, repo = slug.partition("/")
    return "%s__%s" % (owner, repo)


def has_files(path: str) -> bool:
    """Any file outside .git -> the clone is not a skeleton."""
    try:
        for dp, dn, fn in os.walk(path):
            if dp.endswith(".git") or os.sep + ".git" + os.sep in dp:
                continue
            if fn:
                return True
    except OSError:
        return False
    return False


def find_existing(slug: str) -> str:
    name = dirname_for(slug)
    for root in SEARCH_ROOTS:
        p = os.path.join(root, name)
        if os.path.isdir(p) and has_files(p):
            return p
    return ""


def load_state() -> dict:
    try:
        with open(STATE, encoding="utf-8") as fh:
            d = json.load(fh)
        if isinstance(d, dict):
            d.setdefault("done", {})
            d.setdefault("deferred", {})
            d.setdefault("failed", {})
            return d
    except Exception:  # noqa: BLE001
        pass
    return {"done": {}, "deferred": {}, "failed": {}}


def save_state(state: dict) -> None:
    tmp = STATE + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(state, fh, ensure_ascii=False, indent=1)
    os.replace(tmp, STATE)


def _env():
    return dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_ASKPASS="echo")


def git_probe(slug: str, target: str, timeout: int) -> tuple[bool, str, int]:
    """Clone commit+trees only, count files.  Returns (ok, info, file_count)."""
    url = "https://github.com/%s.git" % slug
    cmd = ["git", "-c", "core.longpaths=true", "clone", "--depth", "1",
           "--single-branch", "--filter=blob:none", "--no-checkout", "--quiet",
           url, target]
    t0 = time.time()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True,
                           timeout=timeout, env=_env())
    except subprocess.TimeoutExpired:
        shutil.rmtree(target, ignore_errors=True)
        return False, "probe timeout %ds" % timeout, 0
    if p.returncode != 0:
        err = (p.stderr or "").strip().splitlines()
        shutil.rmtree(target, ignore_errors=True)
        return False, (err[-1][:200] if err else "git rc=%d" % p.returncode), 0
    ls = subprocess.run(["git", "-C", target, "ls-tree", "-r", "--name-only",
                         "HEAD"], capture_output=True, text=True,
                        timeout=timeout, env=_env())
    if ls.returncode != 0:
        shutil.rmtree(target, ignore_errors=True)
        return False, "ls-tree failed: %s" % (ls.stderr or "").strip()[:120], 0
    n = len([x for x in (ls.stdout or "").splitlines() if x.strip()])
    return True, "probe %.0fs" % (time.time() - t0), n


def git_checkout(target: str, timeout: int) -> tuple[bool, str]:
    t0 = time.time()
    cmd = ["git", "-c", "core.longpaths=true", "-C", target, "checkout", "-f",
           "HEAD", "--", "."]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                           env=_env())
    except subprocess.TimeoutExpired:
        return False, "checkout timeout %ds" % timeout
    if p.returncode != 0:
        err = (p.stderr or "").strip().splitlines()
        return False, (err[-1][:200] if err else "checkout rc=%d" % p.returncode)
    if not has_files(target):
        return False, "checkout produced no files"
    return True, "checkout %.0fs" % (time.time() - t0)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--checkout-timeout", type=int, default=7200)
    ap.add_argument("--max-files", type=int, default=3000)
    ap.add_argument("--floor-gb", type=float, default=1.5)
    ap.add_argument("--retry-deferred", action="store_true")
    ap.add_argument("--status", action="store_true")
    args = ap.parse_args()

    todo = pending_slugs()
    state = load_state()

    if args.status:
        on_disk = [s for s in todo if find_existing(s)]
        deferred = [s for s in todo if s.lower() in state.get("deferred", {})]
        print(json.dumps({
            "pending_list": len(todo),
            "on_disk_anywhere": len(on_disk),
            "deferred_big": len(deferred),
            "done_in_state": len(state.get("done", {})),
            "failed_in_state": len(state.get("failed", {})),
            "E_free_gb": round(free_gb("E:\\"), 2),
        }, indent=1))
        return 0

    os.makedirs(PRIMARY_ROOT, exist_ok=True)
    log("=== clone_1000_to_usb start: todo=%d E_free=%.2fGB floor=%.1f "
        "max_files=%d ===" % (len(todo), free_gb("E:\\"), args.floor_gb,
                              args.max_files))

    n_done = n_skip = n_def = n_fail = 0
    started = time.time()

    for i, slug in enumerate(todo, 1):
        if args.limit and n_done >= args.limit:
            break
        key = slug.lower()

        existing = find_existing(slug)
        if existing:
            n_skip += 1
            # ensure the registry knows about it (card = honest scan of the tree)
            _card(slug, existing)
            continue

        if key in state.get("deferred", {}) and not args.retry_deferred:
            n_skip += 1
            continue

        if free_gb("E:\\") < args.floor_gb:
            log("STOP: E: free %.2fGB < floor %.1fGB (cloned %d this run)"
                % (free_gb("E:\\"), args.floor_gb, n_done))
            break

        target = os.path.join(PRIMARY_ROOT, dirname_for(slug))
        if os.path.isdir(target):
            shutil.rmtree(target, ignore_errors=True)

        ok, info, nfiles = git_probe(slug, target, args.timeout)
        if not ok:
            n_fail += 1
            state.setdefault("failed", {})[key] = {
                "at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "error": info}
            save_state(state)
            log("[%d/%d] FAIL %s — %s" % (i, len(todo), slug, info))
            continue

        if nfiles > args.max_files:
            shutil.rmtree(target, ignore_errors=True)
            n_def += 1
            state.setdefault("deferred", {})[key] = {
                "files": nfiles, "at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
            save_state(state)
            log("[%d/%d] DEFER %s — %d files (> %d), probing cost %s"
                % (i, len(todo), slug, nfiles, args.max_files, info))
            continue

        ok2, info2 = git_checkout(target, args.checkout_timeout)
        if not ok2:
            shutil.rmtree(target, ignore_errors=True)
            n_fail += 1
            state.setdefault("failed", {})[key] = {
                "at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "error": info2}
            save_state(state)
            log("[%d/%d] FAIL %s — %s (%d files)" % (i, len(todo), slug,
                                                    info2, nfiles))
            continue

        n_done += 1
        state.setdefault("done", {})[key] = {
            "path": target, "files": nfiles,
            "at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
        save_state(state)
        log("[%d/%d] CLONED %s (%d files; %s; %s) E_free=%.2fGB"
            % (i, len(todo), slug, nfiles, info, info2, free_gb("E:\\")))

        _card(slug, target)

        if n_done % 5 == 0:
            save_state(state)

    save_state(state)
    log("=== done: cloned=%d skipped=%d deferred=%d failed=%d elapsed=%.0fs "
        "E_free=%.2fGB ===" % (n_done, n_skip, n_def, n_fail,
                               time.time() - started, free_gb("E:\\")))
    return 0


def _card(slug: str, target: str) -> None:
    """Scan the verified clone -> card + queue row (no new clone attempt)."""
    try:
        sys.path.insert(0, os.path.join(ROOT, "scripts"))
        os.environ["OKTIMAS_CLONE_ROOTS"] = PRIMARY_ROOT
        import integrate_repo as ir
        ir.CLONE_ROOTS = [PRIMARY_ROOT]
        ir.D_ROOT = PRIMARY_ROOT
        res = ir.integrate(slug, do_clone=False, metadata=True)
        ir.flush_queue()
        log("    card: %s" % res)
    except Exception as exc:  # noqa: BLE001
        log("    card FAILED: %s: %s" % (type(exc).__name__, exc))


if __name__ == "__main__":
    sys.exit(main())
