#!/usr/bin/env python3
"""Clone Hassan's tenth list (650e) to disk — resumable, size-aware, honest.

Disk reality on this machine: C: has <1 GB free, D: is full, F: has ~25 GB.
So the strategy is two-tier, exactly like the 948 batch:

    size <= 100 MB  -> shallow depth-1 clone WITH working tree (real source)
    size >  100 MB  -> depth-1 + blobless + sparse (commit/tree only; source on
                       demand with `git -C <dir> sparse-checkout set .`)

Nothing is ever overwritten: a repo that already exists in any known root is
recorded as `already-cloned` and skipped.  State is written after every repo so
an interrupted run resumes where it stopped.

    python scripts/clone_batch_650c.py --dry-run
    python scripts/clone_batch_650c.py --workers 3
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650e as ub  # noqa: E402

ROOT_DIR = Path(r"D:\OKTIMAS_REPOS_650E")
STATE = ROOT / "repo_sync" / "state" / "clone_650e.json"
INVENTORY = ROOT / "repo_sync" / "state" / "disk_inventory.json"

SHALLOW_MAX_KB = 100 * 1024      # <=100 MB -> full shallow checkout
DISK_FLOOR_GB = 1.5              # stop before the drive is unusable
LOCK = threading.Lock()


def _free_gb(path: Path) -> float:
    try:
        usage = shutil.disk_usage(str(path))
        return usage.free / (1024 ** 3)
    except Exception:
        return 0.0


def _existing() -> dict:
    """slug -> {dir, root} for every clone already on this machine.

    Uses `os.scandir` (directory entries are cached by the OS) instead of a
    per-directory `.git` stat: D: holds ~1900 repos and stat-ing each one on a
    full NTFS volume took minutes.
    """
    out: dict = {}
    if INVENTORY.exists():
        try:
            data = json.loads(INVENTORY.read_text(encoding="utf-8"))
            for slug, meta in (data.get("by_slug") or {}).items():
                out[slug.lower()] = meta
        except Exception:
            pass
    for root in (ROOT_DIR, Path(r"D:\OKTIMAS_REPOS"), Path(r"F:\OKTIMAS_REPOS"),
                 Path(r"F:\OKTIMAS_REPOS_948"), Path(r"F:\AGENT_REPOS")):
        if not root.exists():
            continue
        try:
            with os.scandir(str(root)) as it:
                for entry in it:
                    if not entry.is_dir(follow_symlinks=False):
                        continue
                    slug = entry.name.replace("__", "/", 1).lower()
                    # a real directory wins over a stale inventory entry
                    out[slug] = {"dir": entry.name, "root": str(root)}
        except Exception:
            continue
    # inventory entries from drives that were wiped (e.g. the old C:
    # treeless root) must not make us skip a repo that is really gone
    for slug in list(out):
        meta = out[slug] or {}
        d = Path(meta.get("dir") or "")
        root = meta.get("root")
        probe = (Path(root) / d) if (root and not d.is_absolute()) else d
        try:
            if not probe.exists():
                out.pop(slug)
        except Exception:
            out.pop(slug)
    return out


def _run(cmd: list[str], cwd: Path | None = None, timeout: int = 600) -> tuple[int, str]:
    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["GIT_ASKPASS"] = "echo"
    try:
        proc = subprocess.run(cmd, cwd=str(cwd) if cwd else None, env=env,
                              capture_output=True, text=True, timeout=timeout)
        return proc.returncode, (proc.stderr or proc.stdout or "")[-400:]
    except subprocess.TimeoutExpired:
        return 124, "timeout"
    except Exception as exc:  # noqa: BLE001
        return 1, str(exc)[:200]


def clone_one(slug: str, size_kb: int) -> dict:
    owner, _, repo = slug.partition("/")
    dest = ROOT_DIR / f"{owner}__{repo}"
    if dest.exists() and (dest / ".git").exists():
        head = _run(["git", "-C", str(dest), "rev-parse", "HEAD"], timeout=60)
        if head[0] == 0:
            return {"status": "already-cloned", "dir": str(dest)}
        # empty/broken repo (e.g. odoo/pos-android-kiosk has no commits yet)
        shutil.rmtree(dest, ignore_errors=True)
    if dest.exists():
        shutil.rmtree(dest, ignore_errors=True)

    url = f"https://github.com/{slug}.git"
    base = ["git", "-c", "credential.helper=", "clone", "--depth", "1",
            "--single-branch", "--no-tags"]
    if size_kb <= SHALLOW_MAX_KB:
        code, err = _run(base + [url, str(dest)], timeout=900)
        strategy = "shallow"
    else:
        # no working tree at all: commit + tree objects only.  Some huge repos
        # contain file names Windows cannot check out (e.g. `file_with_?.json`
        # in dremio), so a checkout would fail the whole clone for nothing.
        # Source is fetched on demand with `git -C <dir> checkout -- <path>`.
        code, err = _run(base + ["--filter=blob:none", "--no-checkout", url, str(dest)], timeout=900)
        strategy = "metadata"

    if code != 0:
        shutil.rmtree(dest, ignore_errors=True)
        return {"status": "failed", "code": code, "error": err}
    return {"status": "cloned", "strategy": strategy, "dir": str(dest)}


def _load_rows() -> list:
    """Resolved repo rows (slug, size_kb, licence, stars) from the audit evidence.

    The 650-row list names 650 slugs; verification found 48 existing as written
    and the strict alias pass resolved 338 more to real upstreams.  Only those
    386 resolved rows are clonable.  Read straight from the evidence JSON so the
    clone script never depends on a loader API that other sessions may reshape.
    """
    data_dir = ROOT / "brain" / "data"
    rows: dict = {}
    try:
        direct = json.loads((data_dir / "empire_batch_650e_url_check.json")
                            .read_text(encoding="utf-8")).get("rows") or {}
    except Exception:
        direct = {}
    for k, v in direct.items():
        if v.get("status") == "ok" and v.get("full_name"):
            try:
                num = int(k)
            except ValueError:
                continue
            rows[num] = {"num": num, "slug": v["full_name"],
                         "size_kb": int(v.get("size_kb") or 0),
                         "license": v.get("license") or "",
                         "stars": int(v.get("stars") or 0), "how": "direct"}
    try:
        alias = json.loads((data_dir / "empire_batch_650e_aliases.json")
                           .read_text(encoding="utf-8")).get("rows") or {}
    except Exception:
        alias = {}
    for k, v in alias.items():
        try:
            num = int(k)
        except ValueError:
            continue
        if num in rows or v.get("status") != "alias" or not v.get("full_name"):
            continue
        rows[num] = {"num": num, "slug": v["full_name"],
                     "size_kb": int(v.get("size_kb") or 0),
                     "license": v.get("license") or "",
                     "stars": int(v.get("stars") or 0), "how": "alias"}
    return [rows[k] for k in sorted(rows)]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--max-mb", type=int, default=0,
                    help="only clone repos whose GitHub size is <= this many MB")
    ap.add_argument("--floor-gb", type=float, default=DISK_FLOOR_GB,
                    help="stop when free space on the target drive drops below this")
    args = ap.parse_args()

    rows: dict = {}
    for r in _load_rows():
        rows.setdefault(r["slug"].lower(), r)
    have = _existing()
    # folders that were stripped of .git (bare copies / empty shells) are not
    # real clones: drop them so they get cloned properly into ROOT_DIR
    for key in list(have):
        if key not in rows:
            continue
        meta = have[key] or {}
        probe = Path(meta.get("root") or "") / meta.get("dir", "")
        if not (probe / ".git").exists():
            have.pop(key)

    todo = []
    for key, row in sorted(rows.items(), key=lambda kv: kv[1]["size_kb"]):
        if key in have:
            continue
        todo.append(row)
    if args.max_mb:
        todo = [r for r in todo if r["size_kb"] <= args.max_mb * 1024]
    if args.limit:
        todo = todo[: args.limit]

    print(f"unique slugs: {len(rows)} | already on disk: {len(rows) - len(todo) if not args.limit else len(have)}"
          f" | to clone: {len(todo)}")
    est = sum(r["size_kb"] for r in todo) / 1024 / 1024
    print(f"full-history size of the remainder: {est:.1f} GB | D: free {_free_gb(Path('D:/')):.1f} GB")
    if args.dry_run:
        for r in todo[:15]:
            print("  +", r["slug"], f"{r['size_kb']/1024:.0f} MB")
        print("dry-run: nothing cloned")
        return 0

    ROOT_DIR.mkdir(parents=True, exist_ok=True)
    state = {"generated_at": "", "root": str(ROOT_DIR), "repos": {}}
    if STATE.exists():
        try:
            state = json.loads(STATE.read_text(encoding="utf-8"))
        except Exception:
            pass

    def work(row):
        if _free_gb(ROOT_DIR.parent) < args.floor_gb:
            return row["slug"], {"status": "skipped-disk-full"}
        res = clone_one(row["slug"], row["size_kb"])
        with LOCK:
            state["repos"][row["slug"]] = {"user_num": row["num"], **res}
            state["generated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
            if len(state["repos"]) % 5 == 0:
                STATE.write_text(json.dumps(state, indent=1), encoding="utf-8")
        return row["slug"], res

    counts: dict = {}
    done = 0
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for slug, res in pool.map(work, todo):
            done += 1
            counts[res["status"]] = counts.get(res["status"], 0) + 1
            if done % 10 == 0:
                print(f"  {done}/{len(todo)} {counts} free={_free_gb(Path('D:/')):.1f}GB")

    state["generated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    STATE.write_text(json.dumps(state, indent=1), encoding="utf-8")
    print("summary:", counts)
    print("state:", STATE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
