"""Clone the remaining list-905 repos into F: without checking out a work tree.

The machine has very little local space (C/D/F are nearly full; the Google-Drive
mounts hang git).  A `--depth 1 --filter=tree:0 --no-checkout` clone stores only
the commit/graph metadata in `.git` (typically a few hundred KB), which fits in
the remaining F: space.  Any file can later be hydrated on demand:

    git -C <path> sparse-checkout add <subdir>
    git -C <path> checkout -- <file>

    python scripts/clone_905_nocheckout.py --limit 20
    python scripts/clone_905_nocheckout.py
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_905 as ub  # noqa: E402

DEST = Path(r"D:\OKTIMAS_REPOS_905")
MANIFEST = ROOT / "brain" / "data" / "batch_905_clones.json"
COVERAGE = ROOT / "brain" / "data" / "batch_905_clone_coverage.json"
MIN_FREE_MB = 40
TIMEOUT = int(os.environ.get("OKTIMAS_CLONE_TIMEOUT", "150"))

_lock = threading.Lock()
_done = 0


def dir_name(slug: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]", "_", slug.replace("/", "__"))[:120]


def free_mb() -> float:
    try:
        return shutil.disk_usage(DEST).free / (1024 * 1024)
    except OSError:
        return 0.0


def _env() -> dict:
    env = dict(os.environ)
    env.update({"GIT_TERMINAL_PROMPT": "0", "GIT_ASKPASS": "echo",
                "GCM_INTERACTIVE": "never", "GIT_LFS_SKIP_SMUDGE": "1"})
    return env


def clone(slug: str) -> dict:
    global _done
    target = DEST / dir_name(slug)
    if (target / ".git").is_dir():
        with _lock:
            _done += 1
            print("[%d] PRESENT %s" % (_done, slug), flush=True)
        return {"slug": slug, "status": "present", "path": str(target), "bytes": 0}
    if free_mb() < MIN_FREE_MB:
        return {"slug": slug, "status": "skipped_disk_guard", "path": "", "bytes": 0}
    if target.exists():
        shutil.rmtree(target, ignore_errors=True)
    cmd = ["git", "-c", "credential.helper=", "-c", "core.askPass=",
           "clone", "--depth", "1", "--single-branch", "--no-tags", "--quiet",
           "--filter=tree:0", "--no-checkout",
           "https://github.com/%s.git" % slug, str(target)]
    try:
        proc = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, text=True, env=_env(),
                              timeout=TIMEOUT)
        rc = proc.returncode
        msg = (proc.stderr or proc.stdout or "").strip().splitlines()
        msg = msg[-1][:140] if msg else ""
    except Exception as exc:  # noqa: BLE001
        rc, msg = 1, str(exc)[:140]
    if rc == 0 and (target / ".git").is_dir():
        size = sum(f.stat().st_size for f in target.rglob("*") if f.is_file())
        with _lock:
            _done += 1
            print("[%d] CLONED %s (%d KB)" % (_done, slug, size // 1024), flush=True)
        return {"slug": slug, "status": "cloned", "path": str(target), "bytes": size}
    shutil.rmtree(target, ignore_errors=True)
    with _lock:
        _done += 1
        print("[%d] FAILED %s: %s" % (_done, slug, msg), flush=True)
    return {"slug": slug, "status": "failed", "error": msg, "path": "", "bytes": 0}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--skip-failed", action="store_true")
    ap.add_argument("--all", action="store_true",
                    help="ignore the stale coverage file: clone every list repo "
                         "that has no local clone under DEST yet (re-clone after "
                         "the old F: drive was lost)")
    args = ap.parse_args()
    DEST.mkdir(parents=True, exist_ok=True)
    if args.all:
        missing = [r["slug"] for r in ub.repo_rows()
                   if not (DEST / dir_name(r["slug"]) / ".git").is_dir()]
    else:
        try:
            missing = json.loads(COVERAGE.read_text(encoding="utf-8"))["missing"]
        except Exception:
            missing = [r["slug"] for r in ub.repo_rows()]
    if args.skip_failed:
        try:
            prior = {str(r.get("slug", "")).lower(): r
                     for r in json.loads(MANIFEST.read_text(encoding="utf-8"))}
            missing = [s for s in missing
                       if prior.get(s.lower(), {}).get("status") != "failed"]
        except Exception:
            pass
    if args.limit:
        missing = missing[: args.limit]
    print("no-checkout clone: %d repos - D free %.1f MB" % (len(missing), free_mb()), flush=True)
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = [pool.submit(clone, slug) for slug in missing]
        for fut in concurrent.futures.as_completed(futures):
            results.append(fut.result())
            if len(results) % 5 == 0:
                _merge(results)
    _merge(results)
    counts: dict = {}
    for item in results:
        counts[item["status"]] = counts.get(item["status"], 0) + 1
    print("DONE %s - D free %.1f MB" % (json.dumps(counts), free_mb()), flush=True)
    return 0


def _merge(new_rows: list) -> None:
    try:
        rows = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except Exception:
        rows = []
    by_slug = {str(r.get("slug", "")).lower(): r for r in rows if isinstance(r, dict)}
    for row in new_rows:
        by_slug[row["slug"].lower()] = {**by_slug.get(row["slug"].lower(), {}), **row}
    tmp = MANIFEST.with_suffix(".tmp")
    tmp.write_text(json.dumps(list(by_slug.values()), indent=1, ensure_ascii=False),
                   encoding="utf-8")
    os.replace(tmp, MANIFEST)


if __name__ == "__main__":
    sys.exit(main())

