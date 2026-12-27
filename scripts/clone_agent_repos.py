#!/usr/bin/env python3
"""Clone the OKTIMAS AI-agent repo canon into a local mirror.

Source of truth: brain/data/empire_specs.json (1017 curated repos, each with
`slug` = "owner/name"). Clones are SHALLOW (--depth 1, single branch, no tags,
no submodules) because the point is to have the code locally for study and for
the agent to read — not the full history.

Everything lands OUTSIDE the OneDrive repo, on D:, because C: has ~1 GB free and
OneDrive would try to sync thousands of files.

Behaviour:
  * resumes: an existing directory with .git/ is left alone
  * disk guard: stops cleanly if the target drive drops below --min-free-gb
  * per-repo timeout so one dead repo cannot stall the run
  * writes a manifest (cloned/failed/skipped + bytes) you can diff later

Usage:
    python scripts/clone_agent_repos.py                     # clone everything outstanding
    python scripts/clone_agent_repos.py --dry-run           # just print the plan
    python scripts/clone_agent_repos.py --limit 25          # first 25
    python scripts/clone_agent_repos.py --only reasoning    # one domain
    python scripts/clone_agent_repos.py --report            # status only, no cloning
    python scripts/clone_agent_repos.py --verify            # re-check existing clones
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPECS = os.path.join(REPO_ROOT, "brain", "data", "empire_specs.json")
DEFAULT_DEST = r"D:\OKTIMAS_REPOS"
MANIFEST_NAME = "clone_manifest.json"
LOG_NAME = "clone_log.txt"


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def log(path: str, message: str) -> None:
    line = f"[{datetime.now(timezone.utc).strftime('%H:%M:%S')}] {message}"
    print(line, flush=True)
    try:
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    except OSError:
        pass


def dir_name(slug: str) -> str:
    """owner/name -> owner__name, with characters that offend Windows removed."""
    safe = slug.replace("/", "__")
    safe = re.sub(r"[^A-Za-z0-9._-]", "_", safe)
    return safe[:120]


def load_specs(specs_path: str | None = None) -> list[dict]:
    """Read the repo canon (or a frozen snapshot of it).

    The canon is maintained by other agents and grows during a run, which makes
    "clone everything" a moving target. Passing --specs pointing at a snapshot
    pins the list so coverage can actually reach 100%.
    """
    path = specs_path or SPECS
    with open(path, encoding="utf-8") as fh:
        rows = json.load(fh)
    out = []
    for r in rows:
        slug = str(r.get("slug") or "").strip()
        if "/" not in slug:
            continue
        owner, name = slug.split("/", 1)
        if not owner or not name:
            continue
        out.append({
            "num": r.get("num"),
            "slug": slug,
            "owner": owner,
            "name": name,
            "domain": r.get("domain") or "general",
            "license": r.get("license") or "unverified",
            "link_status": r.get("link_status") or "unchecked",
            "dir": dir_name(slug),
        })
    return out


def free_gb(path: str) -> float:
    try:
        usage = shutil.disk_usage(path)
        return usage.free / (1024 ** 3)
    except OSError:
        # fall back to the drive root
        try:
            return shutil.disk_usage(os.path.splitdrive(path)[0] + os.sep).free / (1024 ** 3)
        except OSError:
            return 0.0


def tree_bytes(path: str) -> int:
    total = 0
    for root, _dirs, files in os.walk(path):
        for f in files:
            try:
                total += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
    return total


def is_cloned(path: str) -> bool:
    return os.path.isdir(os.path.join(path, ".git"))


def _has_code(path: str, cap: int = 1) -> bool:
    """True when a checkout directory has at least one non-.git file."""
    n = 0
    try:
        for root, dirs, files in os.walk(path):
            dirs[:] = [d for d in dirs if d != ".git"]
            n += len(files)
            if n >= cap:
                return True
    except OSError:
        return False
    return False


def _head_ok(path: str) -> bool:
    """True when the checkout has a readable HEAD (i.e. is actually usable)."""
    try:
        p = subprocess.run(
            ["git", "-c", "core.protectNTFS=false", "rev-parse", "--verify", "HEAD"],
            cwd=path, capture_output=True, text=True, timeout=30,
            stdin=subprocess.DEVNULL,
            env={**os.environ, "GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never"},
        )
        return p.returncode == 0 and bool((p.stdout or "").strip())
    except (subprocess.TimeoutExpired, OSError):
        return False


def _repair(path: str, url: str, timeout: int, blob_limit: str) -> bool:
    """Complete an interrupted clone in place, reusing whatever is on disk.

    Interrupted clones leave a .git with only objects/ (no HEAD/config/refs), so
    git rejects every command until the skeleton exists. `git init` creates it
    without touching the objects, then a depth-1 fetch pulls only what is
    missing, and reset --hard materialises the working tree.
    """
    def run(args: list[str], t: int = 300) -> tuple[int, str]:
        try:
            p = subprocess.run(
                ["git", "-c", "credential.helper=", "-c", "core.askPass=",
                 "-c", "core.protectNTFS=false", "-c", "core.longpaths=true", *args],
                cwd=path, capture_output=True, text=True, timeout=t,
                stdin=subprocess.DEVNULL,
                env={**os.environ, "GIT_TERMINAL_PROMPT": "0",
                     "GCM_INTERACTIVE": "never", "GIT_LFS_SKIP_SMUDGE": "1"},
            )
            return p.returncode, ((p.stderr or "") + (p.stdout or "")).strip()
        except (subprocess.TimeoutExpired, OSError) as exc:
            return 1, f"error: {exc}"

    code, _ = run(["rev-parse", "--git-dir"], 60)
    if code != 0:
        code, _ = run(["init"], 120)
        if code != 0:
            return False
    code, remotes = run(["remote", "-v"], 60)
    if "origin" not in remotes:
        run(["remote", "add", "origin", url], 60)
    fetch_args = ["fetch", "--depth", "1", "--no-tags", "--force"]
    if blob_limit:
        fetch_args.append(f"--filter=blob:limit={blob_limit}")
    code, _ = run(fetch_args + ["origin", "HEAD"], timeout)
    if code != 0:
        code, _ = run(fetch_args + ["origin", "main"], timeout)
        if code != 0:
            code, _ = run(fetch_args + ["origin", "master"], timeout)
            if code != 0:
                return False
    code, _ = run(["reset", "--hard", "FETCH_HEAD"], 600)
    return code == 0 and _head_ok(path)


def clone_one(spec: dict, dest_root: str, timeout: int, blob_limit: str = "") -> dict:
    target = os.path.join(dest_root, spec["dir"])
    url = f"https://github.com/{spec['slug']}.git"
    started = time.time()

    if is_cloned(target):
        if _head_ok(target):
            return {**spec, "status": "present", "bytes": tree_bytes(target),
                    "seconds": 0.0}
        # .git exists but HEAD is unreadable: a previous run died mid-clone.
        # Repairing reuses the objects already on disk instead of re-downloading
        # the whole repository, which matters because the disk is the bottleneck.
        repaired = _repair(target, url, timeout, blob_limit)
        if repaired:
            return {**spec, "status": "repaired", "bytes": tree_bytes(target),
                    "seconds": round(time.time() - started, 1)}
        # repair failed — fall through to a clean clone
    elif os.path.isdir(target) and _has_code(target):
        # Code is on disk but there is no working git checkout (some cleanups
        # strip .git to save space). The agent can still read this repository, so
        # deleting and re-cloning it would burn disk for nothing.
        return {**spec, "status": "code-only", "bytes": tree_bytes(target),
                "seconds": 0.0}

    # a leftover partial directory from an interrupted run
    if os.path.isdir(target):
        # try to resume it before throwing the objects away
        if os.path.isdir(os.path.join(target, ".git")):
            if _repair(target, url, timeout, blob_limit):
                return {**spec, "status": "repaired", "bytes": tree_bytes(target),
                        "seconds": round(time.time() - started, 1)}
        shutil.rmtree(target, ignore_errors=True)

    # Non-interactive hardening. Without these, Git Credential Manager can pop an
    # interactive prompt and a background clone hangs forever (observed: a repo
    # sat 17+ minutes on `git credential-manager get`). Disabling the helper makes
    # such repos fail fast instead of blocking the whole run.
    env = dict(os.environ)
    env.update({
        "GIT_TERMINAL_PROMPT": "0",     # never ask on the terminal
        "GIT_ASKPASS": "echo",          # no GUI askpass helper
        "GCM_INTERACTIVE": "never",     # Git Credential Manager: no dialogs
        "GIT_CONFIG_NOSYSTEM": "1",     # ignore machine-level config
        "GIT_LFS_SKIP_SMUDGE": "1",     # do not pull LFS blobs
    })

    cmd = [
        "git",
        "-c", "credential.helper=",      # bypass any credential helper entirely
        "-c", "core.askPass=",
        # Some repos ship file names NTFS rejects (fixtures whose name is a path,
        # very long paths). These two settings let more of them land instead of
        # failing the whole clone at checkout time.
        "-c", "core.protectNTFS=false",
        "-c", "core.longpaths=true",
        "clone", "--depth", "1", "--single-branch", "--no-tags", "--quiet",
    ]
    if blob_limit:
        # Disk-saving mode: check out the repo normally, but skip blobs larger
        # than the limit (datasets, checkpoints, media). Small code files are all
        # fetched, so the checkout is readable; anything skipped stays lazy and
        # can be pulled later with a normal `git checkout -- <path>`.
        cmd += [f"--filter=blob:limit={blob_limit}"]
    cmd += [url, target]

    proc = None
    try:
        proc = subprocess.Popen(
            cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, text=True, env=env,
        )
        try:
            _out, err = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            # Kill the WHOLE tree. Killing only the direct child leaves
            # `git remote-https` holding the pipe open, and communicate() would
            # block forever — which is exactly how the run stalled before.
            kill_tree(proc.pid)
            try:
                proc.communicate(timeout=15)
            except subprocess.TimeoutExpired:
                pass
            shutil.rmtree(target, ignore_errors=True)
            return {**spec, "status": "timeout", "error": f">{timeout}s",
                    "seconds": round(time.time() - started, 1)}

        seconds = round(time.time() - started, 1)
        if proc.returncode != 0:
            shutil.rmtree(target, ignore_errors=True)
            lines = (err or "").strip().splitlines()
            return {**spec, "status": "failed",
                    "error": (lines[-1] if lines else "git error")[:200],
                    "seconds": seconds}

        return {**spec, "status": "cloned", "bytes": tree_bytes(target), "seconds": seconds}
    except OSError as exc:
        if proc is not None:
            kill_tree(proc.pid)
        shutil.rmtree(target, ignore_errors=True)
        return {**spec, "status": "error", "error": str(exc)[:200],
                "seconds": round(time.time() - started, 1)}


def kill_tree(pid: int) -> None:
    """Force-kill a process and all of its children (Windows `taskkill /T`)."""
    try:
        if sys.platform == "win32":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)],
                           capture_output=True, timeout=30)
        else:
            os.killpg(os.getpgid(pid), 9)
    except Exception:
        pass


def write_manifest(dest_root: str, results: list[dict], started: str) -> str:
    path = os.path.join(dest_root, MANIFEST_NAME)
    present = [r for r in results if r["status"] in ("cloned", "present")]
    payload = {
        "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "started": started,
        "source": os.path.relpath(SPECS, REPO_ROOT).replace("\\", "/"),
        "dest": dest_root,
        "counts": {},
        "total_bytes": sum(r.get("bytes", 0) for r in present),
        "repos": sorted(results, key=lambda r: (r.get("num") or 0)),
    }
    for r in results:
        payload["counts"][r["status"]] = payload["counts"].get(r["status"], 0) + 1
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=1, ensure_ascii=False)
    return path


# --------------------------------------------------------------------------- #
# main
# --------------------------------------------------------------------------- #
def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dest", default=DEFAULT_DEST)
    ap.add_argument("--specs", default="",
                    help="clone against a frozen canon snapshot instead of the live canon")
    ap.add_argument("--limit", type=int, default=0, help="stop after N clones this run")
    ap.add_argument("--only", default="", help="only this domain")
    ap.add_argument("--timeout", type=int, default=420, help="seconds per repo")
    ap.add_argument("--blob-limit", default="", metavar="SIZE",
                    help="disk-saving mode: skip blobs larger than SIZE (e.g. 500k)")
    ap.add_argument("--min-free-gb", type=float, default=15.0,
                    help="stop cloning when the destination drive falls below this")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--report", action="store_true", help="print status and exit")
    ap.add_argument("--verify", action="store_true", help="re-check existing clones")
    args = ap.parse_args(argv)

    specs = load_specs(args.specs or None)
    if args.only:
        specs = [s for s in specs if s["domain"] == args.only]
    os.makedirs(args.dest, exist_ok=True)
    logfile = os.path.join(args.dest, LOG_NAME)
    manifest_path = os.path.join(args.dest, MANIFEST_NAME)

    if args.report or args.verify:
        existing = 0
        total_bytes = 0
        for s in specs:
            target = os.path.join(args.dest, s["dir"])
            if is_cloned(target):
                existing += 1
                total_bytes += tree_bytes(target)
        print(f"canon repos   : {len(specs)}")
        print(f"cloned        : {existing}")
        print(f"outstanding   : {len(specs) - existing}")
        print(f"mirror size   : {total_bytes / (1024 ** 3):.2f} GB")
        print(f"free on dest  : {free_gb(args.dest):.1f} GB")
        print(f"manifest      : {manifest_path if os.path.isfile(manifest_path) else '(none yet)'}")
        return 0

    def _needs_work(spec: dict) -> bool:
        target = os.path.join(args.dest, spec["dir"])
        if not os.path.isdir(target):
            return True
        if not is_cloned(target):
            # code present without .git is readable — not work for the cloner
            return not _has_code(target)
        return not _head_ok(target)

    pending = [s for s in specs if _needs_work(s)]
    log(logfile, f"canon={len(specs)} pending={len(pending)} dest={args.dest} free={free_gb(args.dest):.1f}GB")

    if args.dry_run:
        by_domain: dict[str, int] = {}
        for s in pending:
            by_domain[s["domain"]] = by_domain.get(s["domain"], 0) + 1
        log(logfile, f"DRY RUN — would clone {len(pending)} repos")
        for d, n in sorted(by_domain.items(), key=lambda kv: -kv[1]):
            log(logfile, f"   {d:<28} {n}")
        return 0

    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    results: list[dict] = []
    done_this_run = 0
    low_disk = False

    for i, spec in enumerate(pending, 1):
        if free_gb(args.dest) < args.min_free_gb:
            low_disk = True
            log(logfile, f"STOP: destination below {args.min_free_gb} GB free")
            break
        if args.limit and done_this_run >= args.limit:
            log(logfile, f"limit reached ({args.limit})")
            break

        res = clone_one(spec, args.dest, args.timeout)
        results.append(res)
        done_this_run += 1
        if res["status"] == "cloned":
            mb = res.get("bytes", 0) / (1024 ** 2)
            log(logfile, f"[{i}/{len(pending)}] ok   {spec['slug']:<52} {mb:7.1f} MB {res['seconds']:5.1f}s")
        elif res["status"] == "repaired":
            mb = res.get("bytes", 0) / (1024 ** 2)
            log(logfile, f"[{i}/{len(pending)}] fix  {spec['slug']:<52} {mb:7.1f} MB {res['seconds']:5.1f}s (resumed)")
        elif res["status"] == "present":
            log(logfile, f"[{i}/{len(pending)}] skip {spec['slug']} (already cloned)")
        else:
            log(logfile, f"[{i}/{len(pending)}] FAIL {spec['slug']:<52} {res['status']}: {res.get('error','')}")

        # checkpoint every 20 repos so an interruption loses nothing
        if done_this_run % 20 == 0:
            all_results = [r for r in results]
            write_manifest(args.dest, all_results, started)
            log(logfile, f"checkpoint — {done_this_run} processed, free={free_gb(args.dest):.1f}GB")

    path = write_manifest(args.dest, results, started)
    counts: dict[str, int] = {}
    for r in results:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    log(logfile, f"run complete: {counts}")
    log(logfile, f"manifest: {path}")
    log(logfile, f"free on dest: {free_gb(args.dest):.1f} GB")
    return 1 if low_disk else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
