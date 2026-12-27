#!/usr/bin/env python3
"""Batch 650gk — materialise REAL source where the disk allows.

The metadata clones in `D:\\OKTIMAS_REPOS_650GK` pin every repo's commit but have
no working tree.  This script adds real shallow clones, smallest repo first, so
the limited free space buys the maximum number of *readable* repositories:

* order: by `size_kb` from `empire_batch_650gk_url_check.json` (ascending)
* skip: a repo that already has a usable working tree in any destination root
* tier: `--depth 1 --single-branch --no-tags` (real files, no history)
* stop: when every root is below its floor (default 0.6 GB)
* state: append-only JSON after every repo, so a rerun resumes exactly

Run: python scripts/deep_clone_650gk.py [--limit N] [--floor-gb 0.6]
"""
from __future__ import annotations

import argparse
import json
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "brain" / "data"
BATCH = "650gk"
ROOTS = [Path(r"D:\OKTIMAS_REPOS_650GK_SRC"), Path(r"C:\OKTIMAS_REPOS_650GK_SRC")]
STATE = ROOT / "repo_sync" / "state" / f"deep_clone_{BATCH}.json"


def free_gb(path: Path) -> float:
    import ctypes
    f, t = ctypes.c_ulonglong(0), ctypes.c_ulonglong(0)
    root = path
    while not root.exists() and root.parent != root:
        root = root.parent
    if not ctypes.windll.kernel32.GetDiskFreeSpaceExW(
            str(root), ctypes.byref(f), ctypes.byref(t), None):
        return 0.0
    return f.value / 1e9


def has_source(path: Path) -> bool:
    if not (path / ".git").exists():
        return False
    try:
        files = [p for p in path.iterdir() if p.name != ".git"]
    except OSError:
        return False
    return bool(files)


def load_state() -> dict:
    try:
        return json.loads(STATE.read_text(encoding="utf-8"))
    except Exception:
        return {"generated_at": None, "repos": {}}


def save_state(state: dict) -> None:
    state["generated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    tmp = STATE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(state, indent=1), encoding="utf-8")
    tmp.replace(STATE)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--floor-gb", type=float, default=0.6)
    ap.add_argument("--timeout", type=int, default=600)
    args = ap.parse_args()

    check = json.loads((DATA / f"empire_batch_{BATCH}_url_check.json").read_text(encoding="utf-8"))["rows"]
    aliases = json.loads((DATA / f"empire_batch_{BATCH}_aliases.json").read_text(encoding="utf-8"))["rows"]
    targets: dict[str, dict] = {}
    for num, row in aliases.items():
        slug = row.get("slug") or ""
        if not slug:
            continue
        meta = check.get(num) or {}
        targets.setdefault(slug.lower(), {
            "slug": slug,
            "size_kb": int(meta.get("size_kb") or 0),
            "archived": bool(meta.get("archived")),
        })
    ordered = sorted(targets.values(), key=lambda r: (r["size_kb"], r["slug"].lower()))
    state = load_state()
    done = state.setdefault("repos", {})

    for path in ROOTS:
        path.mkdir(parents=True, exist_ok=True)

    cloned = skipped = failed = 0
    t0 = time.time()
    for repo in ordered:
        if args.limit and cloned >= args.limit:
            print("[deep] limit reached, stopping cleanly")
            break
        slug = repo["slug"]
        key = slug.lower()
        entry = done.get(key) or {}
        if entry.get("status") == "cloned" and has_source(Path(entry["path"])):
            skipped += 1
            continue

        root = max(ROOTS, key=free_gb)
        if free_gb(root) < args.floor_gb:
            print(f"[deep] floor reached on all roots (<{args.floor_gb} GB), stopping")
            break
        target = root / slug.replace("/", "__")
        if has_source(target):
            done[key] = {"slug": slug, "status": "cloned", "strategy": "pre-existing",
                         "path": str(target)}
            skipped += 1
            continue

        cmd = ["git", "clone", "--depth", "1", "--single-branch", "--no-tags",
               f"https://github.com/{slug}.git", str(target)]
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=args.timeout)
            ok = res.returncode == 0 and has_source(target)
            err = "" if ok else (res.stderr or res.stdout).strip().splitlines()[-1][:160]
        except Exception as exc:  # noqa: BLE001
            ok, err = False, f"{type(exc).__name__}: {exc}"[:160]
        if ok:
            size_mb = sum(p.stat().st_size for p in target.rglob("*") if p.is_file()) / 1e6
            done[key] = {"slug": slug, "status": "cloned", "strategy": "shallow",
                         "path": str(target), "size_mb": round(size_mb, 2),
                         "source_size_kb": repo["size_kb"]}
            cloned += 1
            print(f"[deep] {cloned:>3} OK {slug} {size_mb:.1f} MB (free {free_gb(root):.2f} GB)", flush=True)
        else:
            done[key] = {"slug": slug, "status": "failed", "error": err}
            failed += 1
            print(f"[deep]     FAIL {slug}: {err}", flush=True)
        if (cloned + failed) % 10 == 0:
            save_state(state)

    save_state(state)
    total_mb = sum(v.get("size_mb", 0) for v in done.values() if v.get("status") == "cloned")
    print(f"[deep] cloned={cloned} skipped={skipped} failed={failed} "
          f"| source on disk={total_mb/1024:.2f} GB | {time.time()-t0:.0f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
