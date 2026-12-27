"""Re-clone list-905 repos whose existing directory is not a usable git repo.

Some directories in the shared stores are interrupted clones (`.git` exists but
HEAD is missing) or stale skeletons.  This script ignores them, clones a fresh
`--depth 1 --filter=tree:0 --no-checkout` copy into `F:\OKTIMAS_REPOS_905`, and
verifies `git rev-parse HEAD` before recording success.

    python scripts/repair_905_clones.py --workers 4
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
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

DEST = Path(r"F:\OKTIMAS_REPOS_905")
BAD_FILE = ROOT / "brain" / "data" / "batch_905_clone_bad.json"
MANIFEST = ROOT / "brain" / "data" / "batch_905_clones.json"
TIMEOUT = int(os.environ.get("OKTIMAS_CLONE_TIMEOUT", "500"))

_lock = threading.Lock()
_done = 0


def dir_name(slug: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]", "_", slug.replace("/", "__"))[:120]


def env() -> dict:
    e = dict(os.environ)
    e.update({"GIT_TERMINAL_PROMPT": "0", "GIT_ASKPASS": "echo",
              "GCM_INTERACTIVE": "never", "GIT_LFS_SKIP_SMUDGE": "1"})
    return e


def valid(path: Path) -> bool:
    try:
        out = subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"],
                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                             text=True, timeout=15)
        return out.returncode == 0 and len(out.stdout.strip()) >= 7
    except Exception:
        return False


def repair(slug: str) -> dict:
    global _done
    target = DEST / dir_name(slug)
    if target.exists():
        shutil.rmtree(target, ignore_errors=True)
    if target.exists():
        subprocess.run(["cmd", "/c", "rmdir", "/s", "/q", str(target)],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    cmd = ["git", "-c", "credential.helper=", "-c", "core.askPass=",
           "clone", "--depth", "1", "--single-branch", "--no-tags", "--quiet",
           "--filter=tree:0", "--no-checkout",
           "https://github.com/%s.git" % slug, str(target)]
    try:
        proc = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, text=True, env=env(),
                              timeout=TIMEOUT)
        rc = proc.returncode
        msg = (proc.stderr or proc.stdout or "").strip().splitlines()
        msg = msg[-1][:140] if msg else ""
    except Exception as exc:  # noqa: BLE001
        rc, msg = 1, str(exc)[:140]
    ok = rc == 0 and valid(target)
    with _lock:
        _done += 1
        print("[%d] %s %s%s" % (_done, "REPAIRED" if ok else "FAILED", slug,
                                "" if ok else ": " + msg), flush=True)
    if not ok:
        shutil.rmtree(target, ignore_errors=True)
        return {"slug": slug, "status": "failed", "error": msg, "path": "", "bytes": 0}
    size = sum(f.stat().st_size for f in target.rglob("*") if f.is_file())
    return {"slug": slug, "status": "repaired", "path": str(target), "bytes": size}


def merge(rows: list) -> None:
    try:
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except Exception:
        data = []
    by = {str(r.get("slug", "")).lower(): r for r in data if isinstance(r, dict)}
    for row in rows:
        by[row["slug"].lower()] = {**by.get(row["slug"].lower(), {}), **row}
    tmp = MANIFEST.with_suffix(".tmp")
    tmp.write_text(json.dumps(list(by.values()), indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, MANIFEST)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()
    slugs = []
    for item in json.loads(BAD_FILE.read_text(encoding="utf-8")):
        slug = item[0] if isinstance(item, (list, tuple)) else item.get("slug")
        if slug:
            slugs.append(slug)
    print("repairing %d clones into %s" % (len(slugs), DEST), flush=True)
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        for fut in concurrent.futures.as_completed([pool.submit(repair, s) for s in slugs]):
            results.append(fut.result())
            if len(results) % 5 == 0:
                merge(results)
    merge(results)
    counts: dict = {}
    for row in results:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    print("DONE", json.dumps(counts), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
