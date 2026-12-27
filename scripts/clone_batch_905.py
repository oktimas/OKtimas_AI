"""Clone every repo of Hassan's sixth list (905 rows / 591 repos) Ã¢â‚¬â€ disk-safe.

Why sparse: the machine has limited free space, and a full checkout of PyTorch,
TensorFlow, LLVM or Rust would blow it.  Each clone is a real git repository
(`--depth 1 --filter=blob:none --sparse`) with the repository root files
(README, LICENSE, build manifests) checked out and every other file available
on demand via `git sparse-checkout add <path>` Ã¢â‚¬â€ no history, no blobs until
asked for.

Destination: D:\\OKTIMAS_REPOS first (the established clone store), then
C:\\OKTIMAS_REPOS, then skipped with an honest disk-guard status.

    python scripts/clone_batch_905.py --limit 20
    python scripts/clone_batch_905.py

Manifest: brain/data/batch_905_clones.json (written incrementally).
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

DEST_D = r"D:\OKTIMAS_REPOS"
DEST_905 = r"F:\OKTIMAS_REPOS_905"
DEST_F = r"F:\OKTIMAS_REPOS"
DEST_C = r"C:\OKTIMAS_REPOS"
MANIFEST = ROOT / "brain" / "data" / "batch_905_clones.json"

MIN_FREE_D_GB = 2.0
MIN_FREE_C_GB = 1.0
TIMEOUT_S = int(os.environ.get("OKTIMAS_CLONE_TIMEOUT", "180"))

_lock = threading.Lock()
_done = 0


def dir_name(slug: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]", "_", slug.replace("/", "__"))[:120]


def free_gb(path: str) -> float:
    try:
        drive = os.path.splitdrive(path)[0] + os.sep
        return shutil.disk_usage(drive).free / (1024 ** 3)
    except OSError:
        return 0.0


def tree_bytes(path: Path) -> int:
    total = 0
    for root, _dirs, files in os.walk(path):
        for name in files:
            try:
                total += os.path.getsize(os.path.join(root, name))
            except OSError:
                pass
    return total


def find_existing(slug: str) -> Path | None:
    dn = dir_name(slug).lower()
    for base in (DEST_905, DEST_F, DEST_D, DEST_C, str(ROOT / "repos"), str(ROOT / "external")):
        base_path = Path(base)
        if not base_path.is_dir():
            continue
        for child in base_path.iterdir():
            if child.name.lower() == dn and child.is_dir():
                if (child / ".git").is_dir() or any(child.iterdir()):
                    return child
    return None


def _git_env() -> dict:
    env = dict(os.environ)
    env.update({
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_ASKPASS": "echo",
        "GCM_INTERACTIVE": "never",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_LFS_SKIP_SMUDGE": "1",
    })
    return env


def _run(cmd: list[str], cwd: str | None = None) -> tuple[int, str]:
    try:
        proc = subprocess.run(cmd, cwd=cwd, stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              text=True, env=_git_env(), timeout=TIMEOUT_S)
        msg = ((proc.stderr or "") + (proc.stdout or "")).strip().splitlines()
        return proc.returncode, (msg[-1][:160] if msg else "")
    except Exception as exc:  # noqa: BLE001
        return 1, str(exc)[:160]


def clone_one(row: dict) -> dict:
    global _done
    slug = row["slug"]
    num = row["num"]
    existing = find_existing(slug)
    if existing:
        with _lock:
            _done += 1
            print("[%d] PRESENT %s -> %s" % (_done, slug, existing), flush=True)
        return {"num": num, "slug": slug, "status": "present", "path": str(existing),
                "bytes": tree_bytes(existing), "mode": "existing"}

    with _lock:
        f905 = free_gb(DEST_905)
        fd = free_gb(DEST_D)
        ff = free_gb(DEST_F)
        fc = free_gb(DEST_C)
        if f905 >= MIN_FREE_D_GB:
            dest_root = DEST_905
        elif fd >= MIN_FREE_D_GB:
            dest_root = DEST_D
        elif ff >= MIN_FREE_D_GB:
            dest_root = DEST_F
        elif fc >= MIN_FREE_C_GB:
            dest_root = DEST_C
        else:
            dest_root = None
    if dest_root is None:
        return {"num": num, "slug": slug, "status": "skipped_disk_guard",
                "path": "", "bytes": 0, "mode": ""}

    target = Path(dest_root) / dir_name(slug)
    if target.exists():
        shutil.rmtree(target, ignore_errors=True)
    Path(dest_root).mkdir(parents=True, exist_ok=True)
    rc, msg = _run([
        "git", "-c", "credential.helper=", "-c", "core.askPass=",
        "clone", "--depth", "1", "--single-branch", "--no-tags", "--quiet",
        "--filter=blob:none", "--sparse",
        "https://github.com/%s.git" % slug, str(target),
    ])
    if rc != 0:
        shutil.rmtree(target, ignore_errors=True)
        with _lock:
            _done += 1
            print("[%d] FAILED  %s: %s" % (_done, slug, msg), flush=True)
        return {"num": num, "slug": slug, "status": "failed", "error": msg,
                "path": "", "bytes": 0, "mode": "sparse"}

    size = tree_bytes(target)
    with _lock:
        _done += 1
        print("[%d] CLONED  %s (%d KB)" % (_done, slug, size // 1024), flush=True)
    return {"num": num, "slug": slug, "status": "cloned", "path": str(target),
            "bytes": size, "mode": "sparse-root"}


def _save(results: list[dict]) -> None:
    tmp = MANIFEST.with_suffix(".tmp")
    tmp.write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, MANIFEST)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=5)
    args = ap.parse_args()

    rows = ub.repo_rows()
    if args.limit:
        rows = rows[: args.limit]
    print("cloning %d repos Ã‚Â· D %.2f GB Ã‚Â· F %.2f GB Ã‚Â· C %.2f GB free" % (
        len(rows), free_gb(DEST_D), free_gb(DEST_F), free_gb(DEST_C)), flush=True)

    results: list[dict] = []
    started = time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = {pool.submit(clone_one, row): row for row in rows}
        try:
            for index, fut in enumerate(concurrent.futures.as_completed(futures), 1):
                results.append(fut.result())
                if index % 10 == 0:
                    _save(results)
        except KeyboardInterrupt:
            pool.shutdown(wait=False, cancel_futures=True)
            _save(results)
            print("interrupted Ã¢â‚¬â€ saved %d rows" % len(results), flush=True)
            return 130

    counts: dict = {}
    for item in results:
        counts[item["status"]] = counts.get(item["status"], 0) + 1
    total_mb = sum(item.get("bytes", 0) for item in results) / (1024 * 1024)
    _save(results)
    print("DONE %s Ã‚Â· %.1f MB Ã‚Â· %.1f min Ã‚Â· D %.2f GB Ã‚Â· F %.2f GB Ã‚Â· C %.2f GB free" % (
        json.dumps(counts), total_mb, (time.time() - started) / 60,
        free_gb(DEST_D), free_gb(DEST_F), free_gb(DEST_C)), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())



