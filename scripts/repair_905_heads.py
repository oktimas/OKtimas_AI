"""Fix list-905 clones that exist but have an unborn HEAD.

Some no-checkout clones ended up with `.git` but no HEAD commit (interrupted or
server-side ref quirk).  Instead of re-downloading the repo, this script fetches
the default branch head with the same tiny `tree:0` filter and points HEAD at it.

    python scripts/repair_905_heads.py --workers 4
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import subprocess
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

DEST = Path(r"F:\OKTIMAS_REPOS_905")
BAD_FILE = ROOT / "brain" / "data" / "batch_905_clone_bad.json"
MANIFEST = ROOT / "brain" / "data" / "batch_905_clones.json"
TIMEOUT = int(os.environ.get("OKTIMAS_CLONE_TIMEOUT", "300"))

_lock = threading.Lock()
_done = 0


def dir_name(slug: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]", "_", slug.replace("/", "__"))[:120]


def env() -> dict:
    e = dict(os.environ)
    e.update({"GIT_TERMINAL_PROMPT": "0", "GIT_ASKPASS": "echo",
              "GCM_INTERACTIVE": "never", "GIT_LFS_SKIP_SMUDGE": "1"})
    return e


def run(cmd: list[str], cwd: str | None = None) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, cwd=cwd, stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           text=True, env=env(), timeout=TIMEOUT)
        out = (p.stdout or "") + (p.stderr or "")
        return p.returncode, out.strip()
    except Exception as exc:  # noqa: BLE001
        return 1, str(exc)[:160]


def head(path: Path) -> str:
    rc, out = run(["git", "-C", str(path), "rev-parse", "HEAD"])
    return out if rc == 0 else ""


def repair(slug: str) -> dict:
    global _done
    target = DEST / dir_name(slug)
    url = "https://github.com/%s.git" % slug
    if not (target / ".git").is_dir():
        rc, out = run(["git", "-c", "credential.helper=", "-c", "core.askPass=",
                       "clone", "--depth", "1", "--single-branch", "--no-tags",
                       "--quiet", "--filter=tree:0", "--no-checkout", url, str(target)])
        if rc != 0:
            with _lock:
                _done += 1
                print("[%d] CLONE-FAIL %s: %s" % (_done, slug, out[-120:]), flush=True)
            return {"slug": slug, "status": "failed", "error": out[-160:], "path": "", "bytes": 0}

    if not head(target):
        rc, out = run(["git", "-C", str(target), "remote", "set-url", "origin", url])
        rc, ls = run(["git", "ls-remote", "--symref", url, "HEAD"])
        branch = ""
        for line in ls.splitlines():
            if line.startswith("ref:") and "HEAD" in line:
                branch = line.split("ref:", 1)[1].strip().split("HEAD")[0].strip()
                break
        if not branch:
            branch = "main"
        run(["git", "-C", str(target), "fetch", "--depth", "1", "--no-tags",
             "--filter=tree:0", "origin", branch])
        run(["git", "-C", str(target), "update-ref", "refs/heads/" + branch, "FETCH_HEAD"])
        run(["git", "-C", str(target), "symbolic-ref", "HEAD", "refs/heads/" + branch])

    ok = bool(head(target))
    size = sum(f.stat().st_size for f in target.rglob("*") if f.is_file()) if target.exists() else 0
    with _lock:
        _done += 1
        print("[%d] %s %s" % (_done, "FIXED" if ok else "STILL-BAD", slug), flush=True)
    return {"slug": slug, "status": "repaired" if ok else "failed",
            "path": str(target) if ok else "", "bytes": size,
            "error": "" if ok else "no HEAD after fetch"}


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
    DEST.mkdir(parents=True, exist_ok=True)
    print("head-repair: %d repos" % len(slugs), flush=True)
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
