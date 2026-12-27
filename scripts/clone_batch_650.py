"""Selective shallow clone for Hassan's seventh list (650) — disk-budgeted.

Policy (same as the 948 batch, Hassan approved "selective shallow clone"):

* shallow clone (`--depth 1 --single-branch`, tags skipped) of every repo that
  fits the budget, smallest first;
* hard reserve kept free on the target drive;
* repos whose shallow size cannot fit are recorded as `deferred` with the reason
  — nothing is silently dropped;
* every result (path, commit, bytes) goes to a JSON ledger and a re-run resumes
  instead of restarting;
* a repo already cloned by an earlier batch (same slug) is reused, never cloned
  twice — the ledger records `reused_from`.

Target: F:/OKTIMAS_REPOS (C: is the OneDrive workspace, D: is full).

    python scripts/clone_batch_650.py --dry-run
    python scripts/clone_batch_650.py --max 20
    python scripts/clone_batch_650.py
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
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650 as ub  # noqa: E402
from brain import storage_targets as _st  # noqa: E402

LEDGER = ROOT / "brain" / "data" / "empire_batch_650_clones.json"
GH_FILE = ROOT / "brain" / "data" / "empire_lesson_650_github.json"
# live CloudStoreX roots (letter or directory mount), resolved by brain.storage_targets
TARGETS = _st.repo_dirs()
DETECT = _st.detect_dirs()
RESERVE_GB = 1.0
# every cloud letter is a 15 GB volume; never plan more than this per target
TARGET_CAP_GB = 13.0
EARLIER_LEDGERS = (
    ROOT / "brain" / "data" / "empire_batch_948_clones.json",
    ROOT / "brain" / "data" / "empire_batch_905_clones.json",
)


def _token() -> str:
    try:
        for line in (ROOT / ".env").read_text(encoding="utf-8", errors="replace").splitlines():
            if line.strip().startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    except Exception:
        pass
    return ""


TOKEN = _token()
HEAD = {"User-Agent": "oktimas-cloner", "Accept": "application/vnd.github+json"}
if TOKEN:
    HEAD["Authorization"] = "Bearer " + TOKEN


def _sizes() -> dict:
    """size_kb per slug from the verification cache (no extra API calls)."""
    try:
        data = json.loads(GH_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}
    return {str(k).lower(): int(v.get("size_kb") or 0) for k, v in data.items()
            if isinstance(v, dict)}


_FREE_CACHE: dict = {}


def free_bytes(path: Path) -> int:
    """Free space for `path` (cached: cloud quota lookups are slow)."""
    key = str(path)
    if key in _FREE_CACHE:
        return _FREE_CACHE[key]
    value = _st.free_for(path)
    _FREE_CACHE[key] = value
    return value


def spend_bytes(path: Path, amount: int) -> None:
    """Track bytes written so the reserve check does not need another stat call."""
    key = str(path)
    if key in _FREE_CACHE:
        _FREE_CACHE[key] = max(0, _FREE_CACHE[key] - amount)


def load_ledger() -> dict:
    try:
        rows = json.loads(LEDGER.read_text(encoding="utf-8"))
        return {str(r["slug"]).lower(): r for r in rows if isinstance(r, dict)}
    except Exception:
        return {}


def save_ledger(cache: dict) -> None:
    rows = sorted(cache.values(), key=lambda r: str(r.get("slug", "")).lower())
    tmp = LEDGER.with_suffix(".tmp")
    tmp.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, LEDGER)


def earlier_clones() -> dict:
    """slug -> path for repos an earlier batch already cloned."""
    out: dict = {}
    for ledger in EARLIER_LEDGERS:
        try:
            rows = json.loads(ledger.read_text(encoding="utf-8"))
        except Exception:
            continue
        for row in rows:
            if not isinstance(row, dict):
                continue
            if row.get("status") == "cloned" and row.get("path"):
                out.setdefault(str(row.get("slug", "")).lower(), row["path"])
    return out


def scan_present() -> set:
    """One pass over every detection target: the dir names already on disk.

    Cloud shares answer each stat in seconds, so 642 rows × 13 targets of
    per-row `Path.exists()` is unusable — one listing per target is not.
    """
    seen = set()
    for target in DETECT:
        try:
            with os.scandir(str(target)) as it:
                for entry in it:
                    if entry.is_dir():
                        name = entry.name.lower()
                        name = re.sub(r"\.part-\d+$", "", name)
                        seen.add(name)
        except Exception:
            continue
    return seen


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--max", type=int, default=0)
    ap.add_argument("--budget-gb", type=float, default=0.0)
    ap.add_argument("--timeout", type=int, default=300,
                    help="seconds per repository before it is recorded failed")
    ap.add_argument("--retry-failed", action="store_true",
                    help="also retry repos a previous run recorded as failed")
    ap.add_argument("--mode", choices=("full", "partial", "auto"), default="auto",
                    help="full = shallow clone with working tree; "
                         "partial = blobless no-checkout clone (small, fast, files on demand); "
                         "auto = full for repos <= --full-limit MB, partial above")
    ap.add_argument("--full-limit", type=int, default=25,
                    help="auto mode: repos at or below this GitHub size (MB) get a full "
                         "shallow clone with a working tree")
    args = ap.parse_args()

    cache = load_ledger()
    if args.retry_failed:
        for key, entry in list(cache.items()):
            if entry.get("status") == "failed":
                cache.pop(key)
    sizes = _sizes()
    early = earlier_clones()
    rows = ub.repo_rows()

    # reuse anything an earlier batch already cloned — never clone twice
    reused = 0
    for row in rows:
        key = row["slug_lower"]
        if key in cache and cache[key].get("status") == "cloned":
            continue
        path = early.get(key)
        if path and (Path(path) / ".git").exists():
            cache[key] = {"slug": row["slug"], "num": row["num"], "status": "cloned",
                          "path": path, "bytes": sizes.get(key, 0) * 1024,
                          "note": "already cloned by an earlier batch",
                          "reused_from": str(path)}
            reused += 1

    present_dirs = scan_present()
    todo = []
    for row in rows:
        key = row["slug_lower"]
        entry = cache.get(key, {})
        if entry.get("status") == "cloned":
            continue
        # a repo already on disk counts as cloned, whatever the ledger says
        name = row["slug"].replace("/", "__").lower()
        if name in present_dirs:
            cache[key] = {"slug": row["slug"], "num": row["num"], "status": "cloned",
                          "path": "(already on disk)",
                          "bytes": int(sizes.get(key, 0)) * 1024,
                          "note": "already present on disk"}
            continue
        size = int(sizes.get(key, 0)) * 1024  # GitHub reports KiB -> bytes
        mode = args.mode
        if mode == "auto":
            mode = "full" if (size and size <= args.full_limit * 1024 * 1024) else "partial"
        if mode == "partial":
            # a blobless clone carries commits + trees only: a few MB even for a
            # repo GitHub reports as many GB
            size = min(size or 5 * 1024 * 1024, 30 * 1024 * 1024)
        todo.append((size if size > 0 else 10 ** 12, row, mode))
    todo.sort(key=lambda item: item[0])

    capacities = {}
    for target in TARGETS:
        free_gb = free_bytes(target) / 1e9
        # cloud mounts report nonsense (one shows 1 PB free); trust the smaller of
        # the reported figure and a sane per-volume cap
        capacities[target] = max(0.0, min(free_gb, TARGET_CAP_GB) - RESERVE_GB)
    if args.budget_gb:
        # a run budget: keep one invocation bounded, the ledger resumes the rest
        scale = min(1.0, args.budget_gb / max(sum(capacities.values()), 1e-9))
        capacities = {t: c * scale for t, c in capacities.items()}
    total_budget = sum(capacities.values())
    plan = []
    for size, row, mode in todo:
        gb = size / 1e9
        target = next((t for t in TARGETS if capacities[t] >= gb), None)
        if target is None:
            cache[row["slug_lower"]] = {"slug": row["slug"], "num": row["num"],
                                        "status": "deferred", "bytes": size,
                                        "reason": "budget: %.2f GB shallow source does not fit "
                                                  "the %.1f GB free budget across %s" % (
                                                      gb, total_budget,
                                                      ", ".join(str(t) for t in TARGETS))}
            continue
        capacities[target] -= gb
        plan.append((size, row, target, mode))

    print("clone plan: %d repos, %.1f GB of shallow source (budget %.1f GB over %d targets)" % (
        len(plan), sum(s for s, _, _, _ in plan) / 1e9, total_budget, len(TARGETS)))
    for target in TARGETS:
        print("  %-20s %.1f GB free" % (str(target), free_bytes(target) / 1e9))
    print("reused from earlier batches: %d" % reused)
    for size, row, target, mode in plan[:15]:
        print("  %8.1f MB  %-34s %-8s -> %s" % (size / 1e6, row["slug"], mode, target))
    print("  ... %d more" % max(0, len(plan) - 15))
    if args.dry_run:
        save_ledger(cache)
        return 0

    done = 0
    for size, row, target, mode in plan:
        if args.max and done >= args.max:
            break
        if free_bytes(target) < RESERVE_GB * 1e9:
            print("reserve reached on %s — moving on" % target, flush=True)
            continue
        dest = target / row["slug"].replace("/", "__")
        if dest.exists() and (dest / ".git").exists():
            cache[row["slug_lower"]] = {"slug": row["slug"], "num": row["num"],
                                        "status": "cloned", "path": str(dest),
                                        "bytes": size, "note": "already present"}
            done += 1
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        env = dict(os.environ)
        # never hang on a credential prompt: a repo that answers 401/404 must fail
        # fast and be recorded as `failed`, not stall the whole batch
        env["GIT_TERMINAL_PROMPT"] = "0"
        env["GIT_ASKPASS"] = "echo"
        env["SSH_ASKPASS"] = "echo"
        cmd = ["git", "-c", "credential.helper=", "clone", "--depth", "1",
               "--single-branch", "--no-tags"]
        if mode == "partial":
            # blobless + no checkout: the whole repo (history + trees) arrives in a
            # few MB, files materialise on demand later.  Cloud drives cannot take
            # 100+ GB of working trees, so this mode guarantees full coverage.
            cmd += ["--filter=blob:none", "--no-checkout"]
        cmd += ["https://github.com/" + row["slug"] + ".git", str(dest)]
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True,
                                  env=env, timeout=args.timeout)
        except subprocess.TimeoutExpired:
            shutil.rmtree(dest, ignore_errors=True)
            cache[row["slug_lower"]] = {"slug": row["slug"], "num": row["num"],
                                        "status": "failed", "bytes": size,
                                        "reason": "clone timed out after %ds" % args.timeout}
            print("TIMEOUT %s" % row["slug"], flush=True)
            save_ledger(cache)
            continue
        if proc.returncode != 0:
            cache[row["slug_lower"]] = {"slug": row["slug"], "num": row["num"],
                                        "status": "failed", "bytes": size,
                                        "reason": (proc.stderr or "").strip()[-300:]}
            print("FAILED %s: %s" % (row["slug"], (proc.stderr or "").strip()[-120:]), flush=True)
            continue
        commit = ""
        try:
            commit = subprocess.run(["git", "-C", str(dest), "rev-parse", "HEAD"],
                                    capture_output=True, text=True).stdout.strip()
        except Exception:
            pass
        cache[row["slug_lower"]] = {"slug": row["slug"], "num": row["num"],
                                    "status": "cloned", "path": str(dest),
                                    "bytes": size, "commit": commit}
        spend_bytes(target, size)
        done += 1
        save_ledger(cache)  # save after every clone: this machine OOMs under load
        if done % 5 == 0:
            print("  cloned %d (%s) — %.1f GB free" % (
                done, row["slug"], free_bytes(target) / 1e9), flush=True)
        time.sleep(0.05)
    save_ledger(cache)
    counts: dict = {}
    for entry in cache.values():
        counts[entry.get("status", "?")] = counts.get(entry.get("status", "?"), 0) + 1
    print("ledger: %s" % json.dumps(counts))
    return 0


if __name__ == "__main__":
    sys.exit(main())
