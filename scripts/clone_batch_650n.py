#!/usr/bin/env python3
"""Clone Hassan's thirteenth list (650n) â€” two-phase, resumable, disk-honest.

Disk reality (2026-12-17): C: has ~6.5 GB free; the Google-Drive style 15 GB
mounts (U: V: W: X: Y: Z: G: S: T:) each had 9â€“15 GB free.  The full source set
for 499 repos is ~74 GB of upstream history (shallow clones are much smaller),
so the script fills a **ring of roots**, smallest repos first, and stops at each
root's floor/cap instead of silently dying:

    phase 1  metadata : `git clone --bare --depth 1 --filter=tree:0`
                        one commit per repo, ~25 KB each, all 499 slugs.
    phase 2  source   : `git clone --depth 1 --single-branch`, ascending size,
                        into the first root whose cap/floor allows it.

Every repo is recorded in `repo_sync/state/clone_650n.json` (phase, size, HEAD
sha, actual directory), so an interrupted run resumes, and `--verify` re-checks
each recorded clone with `git rev-parse HEAD`.

    python scripts/clone_batch_650n.py --dry-run
    python scripts/clone_batch_650n.py --phase metadata --workers 4
    python scripts/clone_batch_650n.py --phase source --workers 4 --max-mb 64
    python scripts/clone_batch_650n.py --phase source --time-budget-min 120
    python scripts/clone_batch_650n.py --verify
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650n as ub  # noqa: E402

META_DIR = Path(r"C:\OKTIMAS_REPOS_650n")
STATE = ROOT / "repo_sync" / "state" / "clone_650n.json"

# source roots are discovered at run time: the 15 GB Google-Drive style mounts
# change letters between sessions (U:/V:/W: one day, H:/K:/L: the next), so a
# hard-coded list silently stops working.  `_discover_roots()` keeps the truth.
EXPLICIT_ROOTS: list[tuple[Path, float, int]] = [
    (Path(r"C:\OKTIMAS_REPOS_650n_SRC"), 1.2, 2500),
]
SRC_ROOTS: list[tuple[Path, float, int]] = []       # filled by _discover_roots()


def _discover_roots() -> list[tuple[Path, float, int]]:
    """Every writable fixed drive with room: C: first, then the 15 GB mounts."""
    roots: list[tuple[Path, float, int]] = []
    seen: set[str] = set()
    for letter in "CDEFGHIJKLMNOPQRSTUVWXYZ":
        drive = f"{letter}:\\"
        try:
            usage = shutil.disk_usage(drive)
        except Exception:
            continue
        free_gb = usage.free / (1024 ** 3)
        size_gb = usage.total / (1024 ** 3)
        if free_gb < 2.0:
            continue
        if letter != "C" and not (14.0 < size_gb < 16.0):
            continue          # only Hassan's 15 GB mounts besides the system drive
        if drive.upper() in seen:
            continue
        seen.add(drive.upper())
        root = Path(drive) / "OKTIMAS_REPOS_650n_SRC"
        if letter == "C":
            floor, cap = 1.2, 2500
        else:
            floor = 1.0
            cap = int(max(0.0, (free_gb - floor - 0.5)) * 1000)
        if cap < 200:
            continue
        roots.append((root, floor, cap))
    return roots

SOURCE_MAX_KB = 64 * 1024        # default: clone repos up to 64 MB (p75)
LOCK = threading.Lock()


def _free_gb(path: Path) -> float:
    try:
        return shutil.disk_usage(str(path)).free / (1024 ** 3)
    except Exception:
        return 0.0


def _state() -> dict:
    if STATE.exists():
        try:
            return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"batch": "650n", "rows": {}}


def _save(state: dict) -> None:
    STATE.parent.mkdir(parents=True, exist_ok=True)
    tmp = STATE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(state, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, STATE)


def _run(cmd: list[str], timeout: int = 900) -> tuple[int, str]:
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                              env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
        return proc.returncode, (proc.stderr or proc.stdout or "").strip()[-400:]
    except subprocess.TimeoutExpired:
        return 124, "timeout"
    except Exception as exc:  # noqa: BLE001
        return 1, f"{type(exc).__name__}: {exc}"


def _dir_name(slug: str) -> str:
    return slug.replace("/", "__", 1)


def _head(path: Path) -> str:
    code, out = _run(["git", "-C", str(path), "rev-parse", "HEAD"], timeout=60)
    return out if code == 0 else ""


def _dir_mb(path: Path) -> float:
    try:
        total = 0
        for base, _dirs, files in os.walk(str(path)):
            for f in files:
                try:
                    total += os.path.getsize(os.path.join(base, f))
                except OSError:
                    continue
        return total / (1024 ** 2)
    except Exception:
        return 0.0


def goal_rows() -> list[dict]:
    seen: set[str] = set()
    rows = []
    for row in ub.repo_rows():
        key = row["slug"].lower()
        if key in seen:
            continue
        seen.add(key)
        rows.append(row)
    return rows


# --------------------------------------------------------------------------- #
# phase 1 â€” metadata
# --------------------------------------------------------------------------- #
def phase_metadata(rows: list[dict], workers: int, dry: bool) -> dict:
    META_DIR.mkdir(parents=True, exist_ok=True)
    state = _state()
    todo = [r for r in rows
            if state["rows"].get(r["slug"].lower(), {}).get("phase_meta") != "ok"]
    print(f"[metadata] {len(todo)} to clone ({len(rows) - len(todo)} already ok) -> {META_DIR}")
    if dry:
        return {"todo": len(todo)}

    def work(row):
        slug = row["slug"]
        dest = META_DIR / _dir_name(slug)
        if (dest / "HEAD").exists() and _head(dest):
            return slug, {"phase_meta": "ok", "head": _head(dest), "dir": str(dest)}
        if dest.exists():
            shutil.rmtree(dest, ignore_errors=True)
        code, err = _run(["git", "clone", "--bare", "--depth", "1", "--filter=tree:0",
                          f"https://github.com/{slug}.git", str(dest)])
        ok = code == 0 and (dest / "HEAD").exists()
        return slug, {"phase_meta": "ok" if ok else "failed",
                      "head": _head(dest) if ok else "",
                      "dir": str(dest) if ok else "", "error": "" if ok else err}

    done = 0
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for slug, res in pool.map(work, todo):
            with LOCK:
                state["rows"].setdefault(slug.lower(), {}).update(res)
                done += 1
                if done % 25 == 0:
                    _save(state)
                    print(f"[metadata] {done}/{len(todo)}", flush=True)
    _save(state)
    ok = sum(1 for r in state["rows"].values() if r.get("phase_meta") == "ok")
    print(f"[metadata] ok={ok} failed={len(state['rows']) - ok}")
    return {"ok": ok}


# --------------------------------------------------------------------------- #
# phase 2 â€” source, filling a ring of roots
# --------------------------------------------------------------------------- #
def _root_usage(state: dict) -> dict[str, float]:
    used: dict[str, float] = {}
    for meta in state["rows"].values():
        root = str(meta.get("src_root") or "")
        if root and meta.get("phase_src") == "ok":
            used[root] = used.get(root, 0.0) + float(meta.get("src_mb") or 0.0)
    return used


def _pick_root(state: dict, need_mb: float) -> tuple[Path, float, int] | None:
    """First root with cap/floor room; re-discovers mounts when none is left.

    The 15 GB Google-Drive style mounts come and go between checks (rclone
    reconnects), so a single discovery at start-up is not enough â€” the first
    run stopped after filling C: while six mounts were reachable a minute later.
    """
    global SRC_ROOTS
    for _attempt in range(3):
        used = _root_usage(state)
        for path, floor, cap in SRC_ROOTS:
            drive = str(path)[:3] or path.anchor
            if not os.path.exists(drive):
                continue
            free = _free_gb(Path(drive))
            if free <= floor:
                continue
            if used.get(str(path), 0.0) + need_mb > cap:
                continue
            return path, floor, cap
        fresh = _discover_roots()
        if [str(r) for r in fresh] != [str(r) for r in SRC_ROOTS]:
            SRC_ROOTS = fresh
            print(f"[source] roots refreshed: {[str(r[0])[:2] for r in SRC_ROOTS]}", flush=True)
            continue
        break
    return None


def phase_source(rows: list[dict], workers: int, dry: bool, max_mb: int,
                 time_budget_min: float) -> dict:
    state = _state()
    limit_kb = max_mb * 1024
    pool_rows = [r for r in rows
                 if int(r.get("size_kb") or 0) <= limit_kb
                 and state["rows"].get(r["slug"].lower(), {}).get("phase_src") != "ok"]
    pool_rows.sort(key=lambda r: int(r.get("size_kb") or 0))
    print(f"[source] {len(pool_rows)} candidates <= {max_mb} MB Â· "
          f"C free={_free_gb(ROOT):.2f} GB Â· roots={len(SRC_ROOTS)}")
    if dry:
        return {"todo": len(pool_rows)}

    started = time.time()
    done = 0
    for row in pool_rows:
        if time_budget_min and (time.time() - started) / 60 >= time_budget_min:
            print("[source] time budget reached â€” stopping cleanly")
            break
        slug = row["slug"]
        size_mb = int(row.get("size_kb") or 0) / 1024
        target = _pick_root(state, max(1.0, size_mb * 2.2))
        if target is None:
            print(f"[source] no root with room left for {slug} ({size_mb:.1f} MB) â€” stopping")
            break
        root, floor, cap = target
        dest = root / _dir_name(slug)
        if dest.exists() and _head(dest):
            state["rows"].setdefault(slug.lower(), {}).update(
                {"phase_src": "ok", "src_dir": str(dest), "src_root": str(root),
                 "src_mb": round(_dir_mb(dest), 1)})
            continue
        if dest.exists():
            shutil.rmtree(dest, ignore_errors=True)
        root.mkdir(parents=True, exist_ok=True)
        code, err = _run(["git", "clone", "--depth", "1", "--single-branch",
                          f"https://github.com/{slug}.git", str(dest)])
        ok = code == 0 and _head(dest)
        with LOCK:
            state["rows"].setdefault(slug.lower(), {}).update({
                "phase_src": "ok" if ok else "deferred",
                "src_dir": str(dest) if ok else "",
                "src_root": str(root) if ok else "",
                "src_mb": round(_dir_mb(dest), 1) if ok else 0,
                "src_head": _head(dest) if ok else "",
                "src_error": "" if ok else err,
            })
            done += 1
        if done % 5 == 0:
            _save(state)
            ok_n = sum(1 for r in state["rows"].values() if r.get("phase_src") == "ok")
            print(f"[source] +{done} this run Â· src ok={ok_n} Â· free C={_free_gb(ROOT):.2f} GB",
                  flush=True)
    _save(state)
    ok = sum(1 for r in state["rows"].values() if r.get("phase_src") == "ok")
    print(f"[source] ok={ok}")
    return {"ok": ok}


# --------------------------------------------------------------------------- #
# verify
# --------------------------------------------------------------------------- #
def verify(rows: list[dict]) -> int:
    state = _state()
    bad = 0
    checked = 0
    for row in rows:
        entry = state["rows"].get(row["slug"].lower()) or {}
        if entry.get("phase_meta") == "ok":
            path = META_DIR / _dir_name(row["slug"])
            checked += 1
            head = _head(path)
            if not head or (entry.get("head") and head != entry["head"]):
                bad += 1
                print(f"BAD  meta {row['slug']}  head={head[:12]}")
        if entry.get("phase_src") == "ok":
            path = Path(str(entry.get("src_dir") or ""))
            checked += 1
            head = _head(path) if path.exists() else ""
            if not head or (entry.get("src_head") and head != entry["src_head"]):
                bad += 1
                print(f"BAD  src  {row['slug']}  head={head[:12]} dir={path}")
    print(f"[verify] checked={checked} bad={bad}")
    return 0 if bad == 0 else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", default="all", choices=["metadata", "source", "all"])
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--max-mb", type=int, default=SOURCE_MAX_KB // 1024)
    ap.add_argument("--time-budget-min", type=float, default=0)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()

    rows = goal_rows()
    global SRC_ROOTS
    SRC_ROOTS = _discover_roots()
    print(f"[batch 650n] {len(rows)} unique resolved repos Â· free C={_free_gb(ROOT):.2f} GB "
          f"Â· roots={[str(r[0])[:2] for r in SRC_ROOTS]}")
    if args.verify:
        return verify(rows)
    if args.phase in ("metadata", "all"):
        phase_metadata(rows, args.workers, args.dry_run)
    if args.phase in ("source", "all"):
        phase_source(rows, args.workers, args.dry_run, args.max_mb, args.time_budget_min)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

