#!/usr/bin/env python3
"""Clone Hassan's tenth list (210 repos) into the OKTIMAS clone store.

Disk reality on this machine (measured 2026-12-16): C: 0.2 GB free, D: ~11 GB,
F: <1 GB.  A full source clone of all 210 is several GB, so this script uses the
same two tiers as the earlier batches:

    meta  (all 210)  bare + depth 1 + --filter=tree:0  ->  kilobytes each,
                     still a real git object store with a verifiable HEAD commit
    src   (as fits)  real shallow working tree, smallest repos first, within a
                     budget of (free - 4 GB) so the machine never fills up

Ledger: repo_sync/state/clone_210.json (resumable, --verify re-checks every
clone with `git rev-parse HEAD`).  Nothing is deleted; a row that does not fit
is `deferred` with the reason.

    python scripts/clone_batch_210.py --verify
    python scripts/clone_batch_210.py                 # meta tier for all
    python scripts/clone_batch_210.py --src --budget-gb 6
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

STATUS_FILE = ROOT / "brain" / "data" / "empire_batch_210_status.json"
LEDGER = ROOT / "repo_sync" / "state" / "clone_210.json"
META_DIR = Path(r"D:\OKTIMAS_REPOS_210")
SRC_DIR = Path(r"D:\OKTIMAS_REPOS_210_SRC")
SAFE_GB = 4.0          # never eat the last 4 GB of the drive
GIT = shutil.which("git") or "git"


def _load(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def _save(rows: dict) -> None:
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    payload = {"generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
               "list_id": "210", "meta_dir": str(META_DIR), "src_dir": str(SRC_DIR),
               "rows": rows}
    LEDGER.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")


def _free_gb(path: Path) -> float:
    try:
        return shutil.disk_usage(str(path)).free / (1024 ** 3)
    except Exception:
        return 0.0


def _run(cmd: list[str], cwd: Path | None = None, timeout: int = 900) -> tuple[int, str]:
    try:
        proc = subprocess.run(cmd, cwd=str(cwd) if cwd else None, capture_output=True,
                              text=True, timeout=timeout,
                              env={**__import__("os").environ, "GIT_TERMINAL_PROMPT": "0"})
        out = (proc.stdout or "") + (proc.stderr or "")
        return proc.returncode, out.strip()[:400]
    except subprocess.TimeoutExpired:
        return 124, "timeout"
    except Exception as exc:  # noqa: BLE001
        return 1, str(exc)[:200]


def _dir_size_mb(path: Path) -> float:
    total = 0
    for p in path.rglob("*"):
        try:
            if p.is_file():
                total += p.stat().st_size
        except Exception:
            continue
    return round(total / (1024 ** 2), 2)


def meta_clone(slug: str) -> dict:
    name = slug.replace("/", "__")
    target = META_DIR / (name + ".git")
    if target.exists():
        code, head = _run(["git", "--git-dir", str(target), "rev-parse", "HEAD"])
        if code == 0 and head:
            return {"tier": "meta", "path": str(target), "head": head, "state": "present"}
    META_DIR.mkdir(parents=True, exist_ok=True)
    url = "https://github.com/%s.git" % slug
    code, out = _run([GIT, "clone", "--bare", "--depth", "1", "--filter=tree:0",
                      "--no-tags", url, str(target)], timeout=600)
    if code != 0:
        return {"tier": "meta", "path": str(target), "state": "error", "detail": out}
    code, head = _run(["git", "--git-dir", str(target), "rev-parse", "HEAD"])
    return {"tier": "meta", "path": str(target), "state": "cloned",
            "head": head if code == 0 else "", "size_mb": _dir_size_mb(target)}


def src_clone(slug: str) -> dict:
    name = slug.replace("/", "__")
    target = SRC_DIR / name
    if target.exists():
        code, head = _run([GIT, "-C", str(target), "rev-parse", "HEAD"])
        if code == 0 and head:
            return {"tier": "src", "path": str(target), "head": head, "state": "present"}
    SRC_DIR.mkdir(parents=True, exist_ok=True)
    url = "https://github.com/%s.git" % slug
    code, out = _run([GIT, "clone", "--depth", "1", "--no-tags", url, str(target)],
                     timeout=1800)
    if code != 0:
        return {"tier": "src", "path": str(target), "state": "error", "detail": out}
    code, head = _run([GIT, "-C", str(target), "rev-parse", "HEAD"])
    return {"tier": "src", "path": str(target), "state": "cloned",
            "head": head if code == 0 else "", "size_mb": _dir_size_mb(target)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--src", action="store_true", help="also do real source clones")
    ap.add_argument("--budget-gb", type=float, default=0.0,
                    help="source-clone budget in GB (default: free - %.0f GB)" % SAFE_GB)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    status = _load(STATUS_FILE, {})
    rows = [r for r in (status.get("rows") or []) if r.get("github_status") == "ok"]
    slugs: list[tuple[int, str, int]] = []
    for r in rows:
        slug = r.get("canonical") or r.get("listed_as")
        slugs.append((int(r["num"]), slug, int(r.get("size_kb") or 0)))
    if args.limit:
        slugs = slugs[: args.limit]

    ledger = (_load(LEDGER, {}) or {}).get("rows", {}) or {}

    if args.verify:
        ok = bad = 0
        for num, slug, _ in slugs:
            rec = ledger.get(str(num)) or {}
            path = Path(rec.get("path") or "")
            if not rec or not path.exists():
                print("  --  %-45s no clone recorded" % slug)
                bad += 1
                continue
            if path.name.endswith(".git"):
                code, head = _run(["git", "--git-dir", str(path), "rev-parse", "HEAD"])
            else:
                code, head = _run([GIT, "-C", str(path), "rev-parse", "HEAD"])
            if code == 0 and head:
                rec["head"] = head
                rec["state"] = "verified"
                ok += 1
            else:
                rec["state"] = "broken"
                bad += 1
                print("  !!  %-45s broken" % slug)
        _save(ledger)
        print("verify: %d ok | %d missing/broken" % (ok, bad))
        return 0

    print("meta tier: %d repos -> %s" % (len(slugs), META_DIR))
    done = 0
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        def work(item):
            num, slug, _size = item
            res = meta_clone(slug)
            return num, slug, res

        for num, slug, res in pool.map(work, slugs):
            rec = dict(ledger.get(str(num)) or {})
            rec.update({"slug": slug, **{k: v for k, v in res.items() if k != "tier"}})
            rec.setdefault("meta_state", res.get("state"))
            rec["meta_state"] = res.get("state")
            rec["meta_path"] = res.get("path")
            if res.get("head"):
                rec["meta_head"] = res["head"]
            ledger[str(num)] = rec
            done += 1
            if done % 25 == 0:
                _save(ledger)
                print("  meta %d/%d …" % (done, len(slugs)))

    _save(ledger)
    states: dict[str, int] = {}
    for rec in ledger.values():
        states[rec.get("meta_state", "?")] = states.get(rec.get("meta_state", "?"), 0) + 1
    print("meta states:", states)

    if args.src:
        budget = args.budget_gb or max(0.0, _free_gb(SRC_DIR if SRC_DIR.exists() else Path("D:\\")) - SAFE_GB)
        print("src tier: budget %.2f GB free-space -> %s" % (budget, SRC_DIR))
        # smallest first, skip what is already there
        pending = sorted(((n, s, k) for n, s, k in slugs
                          if (ledger.get(str(n)) or {}).get("src_state") != "cloned"),
                         key=lambda t: t[2])
        used = 0.0
        for num, slug, size_kb in pending:
            size_gb = size_kb / (1024 ** 2)
            rec = ledger.get(str(num)) or {}
            if used + size_gb > budget:
                rec["src_state"] = "deferred"
                rec["src_reason"] = ("%.0f MB does not fit the remaining %.2f GB budget"
                                     % (size_kb / 1024, budget - used))
                ledger[str(num)] = rec
                continue
            res = src_clone(slug)
            rec.update({"src_state": res.get("state"), "src_path": res.get("path")})
            if res.get("head"):
                rec["src_head"] = res["head"]
            if res.get("detail"):
                rec["src_detail"] = res["detail"]
            ledger[str(num)] = rec
            used += res.get("size_mb", size_kb / 1024) / 1024
            if res.get("state") == "cloned":
                print("  src  %-45s %6.1f MB" % (slug, res.get("size_mb", 0)))
        _save(ledger)
        src_states: dict[str, int] = {}
        for rec in ledger.values():
            if "src_state" in rec:
                src_states[rec["src_state"]] = src_states.get(rec["src_state"], 0) + 1
        print("src states:", src_states)
        print("src space used: %.2f GB of %.2f GB budget" % (used, budget))

    print("ledger:", LEDGER)
    return 0


if __name__ == "__main__":
    sys.exit(main())
