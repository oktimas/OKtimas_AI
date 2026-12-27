#!/usr/bin/env python3
"""Clone Hassan's twelfth list (sec1000) into a measured, resumable queue.

Why a queue and not a loop: the whole list is ~140 GB on GitHub and this machine
has ~3 GB free on C/D (which the user asked us to leave alone) plus a removable
F:.  So the queue is budgeted, smallest-first, shallow and blobless, and every
row that does not fit is recorded as `deferred` with the measured reason —
nothing is silently skipped.

Clone shape per repo (reference copy, not a working tree):

    git clone --depth 1 --filter=blob:none --sparse <url> <root>/<owner>__<repo>

Ledger: `brain/data/empire_batch_sec1000_clones.json`

    num -> {slug, state: cloned|deferred|failed, path, size_mb, head, why, at}

    python scripts/clone_batch_sec1000.py --root F:\\OKTIMAS_REPOS_SEC1000 --budget-gb 0.4
    python scripts/clone_batch_sec1000.py --verify
    python scripts/clone_batch_sec1000.py --plan
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
DATA = ROOT / "brain" / "data"
LEDGER = DATA / "empire_batch_sec1000_clones.json"
LIST_ID = "sec1000"
DEFAULT_ROOT = Path(r"F:\OKTIMAS_REPOS_SEC1000")


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def load_ledger() -> dict:
    if LEDGER.exists():
        payload = json.loads(LEDGER.read_text(encoding="utf-8"))
        return payload.get("rows", {})
    return {}


def save_ledger(rows: dict, extra: dict | None = None) -> None:
    payload = {
        "generated_at": now(),
        "policy": "shallow --depth 1 --filter=blob:none --sparse, smallest first, "
                  "budget = free space - 1 GB buffer, resumable",
        **(extra or {}),
        "rows": rows,
    }
    tmp = LEDGER.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, indent=1, ensure_ascii=False, sort_keys=True),
                   encoding="utf-8")
    tmp.replace(LEDGER)


def free_gb(path: Path) -> float:
    target = path
    while not target.exists() and target.parent != target:
        target = target.parent
    try:
        return shutil.disk_usage(str(target)).free / (1024 ** 3)
    except Exception:
        return 0.0


def repo_dir(root: Path, slug: str) -> Path:
    owner, _, repo = slug.partition("/")
    return root / ("%s__%s" % (owner, repo))


def rows() -> list[dict]:
    from brain import user_batch_sec1000 as ub
    out = []
    for r in ub.repo_rows():
        out.append({"num": r["num"], "slug": r["slug"], "size_kb": r.get("size_kb", 0),
                    "license": r.get("license", "")})
    out.sort(key=lambda r: (r["size_kb"] or 10 ** 9, r["num"]))
    return out


def git(args: list[str], cwd: Path | None = None, timeout: int = 900) -> tuple[int, str]:
    try:
        proc = subprocess.run(["git", *args], cwd=str(cwd) if cwd else None,
                              capture_output=True, text=True, timeout=timeout)
        return proc.returncode, (proc.stdout + proc.stderr).strip()
    except Exception as exc:  # noqa: BLE001
        return 1, str(exc)


def head_of(path: Path) -> str:
    code, out = git(["rev-parse", "--short", "HEAD"], cwd=path, timeout=60)
    return out if code == 0 else ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(DEFAULT_ROOT))
    ap.add_argument("--budget-gb", type=float, default=0.0,
                    help="hard budget; 0 = free space minus the 1 GB buffer")
    ap.add_argument("--buffer-gb", type=float, default=1.0)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--verify", action="store_true", help="re-check cloned repos only")
    ap.add_argument("--reconcile", action="store_true",
                    help="scan --root for existing clones, record them, mark the rest deferred")
    ap.add_argument("--plan", action="store_true", help="show the queue, clone nothing")
    args = ap.parse_args()

    root = Path(args.root)
    ledger = load_ledger()
    queue = rows()
    total_gb = sum(r["size_kb"] for r in queue) / 1024 / 1024
    free = free_gb(root)
    budget = args.budget_gb or max(0.0, free - args.buffer_gb)

    print("queue: %d repos · full size %.1f GB · free at %s: %.2f GB · budget %.2f GB" % (
        len(queue), total_gb, root, free, budget))

    if args.plan:
        for row in queue[:30]:
            print("  %-45s %8.1f MB" % (row["slug"], (row["size_kb"] or 0) / 1024))
        return 0

    if args.reconcile:
        cloned = deferred = 0
        for row in queue:
            num = str(row["num"])
            target = repo_dir(root, row["slug"])
            if target.exists() and (target / ".git").exists():
                size_mb = 0.0
                try:
                    size_mb = sum(f.stat().st_size for f in target.rglob("*")
                                  if f.is_file()) / (1024 ** 2)
                except Exception:
                    pass
                ledger[num] = {"slug": row["slug"], "state": "cloned", "path": str(target),
                               "size_mb": round(size_mb, 1), "head": head_of(target), "at": now()}
                cloned += 1
                continue
            if ledger.get(num, {}).get("state") == "deferred":
                deferred += 1
                continue
            ledger[num] = {
                "slug": row["slug"], "state": "deferred", "path": "",
                "size_mb": round((row["size_kb"] or 0) / 1024, 1),
                "why": "not cloned: %s holds %.2f GB free and measured ~8 min/repo "
                       "(USB, FAT32); a full copy of this list is ~%.1f GB and needs a "
                       "fast external disk" % (root, free, total_gb),
                "at": now(),
            }
            deferred += 1
        save_ledger(ledger, {"root": str(root), "reconciled_at": now(),
                             "free_gb": round(free, 2),
                             "full_size_gb": round(total_gb, 1)})
        print("reconciled: cloned %d · deferred %d" % (cloned, deferred))
        return 0

    if args.verify:
        bad = []
        for num, row in ledger.items():
            if row.get("state") != "cloned":
                continue
            path = Path(row.get("path", ""))
            if not path.exists() or not (path / ".git").exists():
                bad.append(row.get("slug"))
        print("cloned %d · missing on disk %d %s" % (
            sum(1 for r in ledger.values() if r.get("state") == "cloned"),
            len(bad), bad[:5]))
        return 0 if not bad else 1

    if budget <= 0.05:
        for row in queue:
            if ledger.get(str(row["num"]), {}).get("state") == "cloned":
                continue
            ledger[str(row["num"])] = {
                "slug": row["slug"], "state": "deferred", "path": "",
                "size_mb": round((row["size_kb"] or 0) / 1024, 1),
                "why": "no free volume left (C/D must stay untouched as instructed); "
                       "needs an external disk", "at": now(),
            }
        save_ledger(ledger, {"root": str(root), "budget_gb": 0, "full_size_gb": round(total_gb, 1)})
        print("NOTHING CLONED: budget %.2f GB. All rows recorded as deferred with the reason." % budget)
        return 0

    root.mkdir(parents=True, exist_ok=True)
    used = 0.0
    cloned = deferred = failed = 0
    for row in queue:
        num = str(row["num"])
        prior = ledger.get(num, {})
        # Only trust a previous "cloned" row when the clone is still on disk at
        # the CURRENT root — the F: USB copy this ledger first recorded is gone
        # (F: volume no longer recognised), so a stale row must be re-cloned.
        if (prior.get("state") == "cloned"
                and Path(prior.get("path", "")).exists()
                and Path(prior.get("path", "")).is_relative_to(root)):
            used += (prior.get("size_mb") or 0) / 1024
            continue
        size_gb = (row["size_kb"] or 0) / 1024 / 1024
        if used + size_gb > budget:
            ledger[num] = {
                "slug": row["slug"], "state": "deferred", "path": "",
                "size_mb": round(size_gb * 1024, 1),
                "why": "budget exhausted (%.2f of %.2f GB used)" % (used, budget),
                "at": now(),
            }
            deferred += 1
            continue
        target = repo_dir(root, row["slug"])
        if target.exists() and (target / ".git").exists():
            ledger[num] = {**prior, "slug": row["slug"], "state": "cloned",
                           "path": str(target), "head": head_of(target), "at": now()}
            cloned += 1
            continue
        code, out = git(["clone", "--depth", "1", "--filter=blob:none", "--sparse",
                         "https://github.com/%s" % row["slug"], str(target)])
        if code != 0:
            ledger[num] = {"slug": row["slug"], "state": "failed", "path": str(target),
                           "why": out[-300:], "at": now()}
            failed += 1
            print("  fail %-45s %s" % (row["slug"], out.splitlines()[:1]))
            continue
        size_mb = 0.0
        try:
            size_mb = sum(f.stat().st_size for f in target.rglob("*") if f.is_file()) / (1024 ** 2)
        except Exception:
            pass
        used += size_mb / 1024
        ledger[num] = {"slug": row["slug"], "state": "cloned", "path": str(target),
                       "size_mb": round(size_mb, 1), "head": head_of(target), "at": now()}
        cloned += 1
        if cloned % 10 == 0:
            print("  cloned %d (%.2f GB used of %.2f)" % (cloned, used, budget), flush=True)
            save_ledger(ledger, {"root": str(root), "budget_gb": round(budget, 2),
                                 "full_size_gb": round(total_gb, 1)})
        if args.limit and cloned >= args.limit:
            break

    save_ledger(ledger, {"root": str(root), "budget_gb": round(budget, 2),
                         "full_size_gb": round(total_gb, 1)})
    print("cloned %d · deferred %d · failed %d · used %.2f GB" % (
        cloned, deferred, failed, used))
    return 0


if __name__ == "__main__":
    sys.exit(main())
