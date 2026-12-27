"""Selective shallow clone for a Hassan repo list — disk-budgeted, resumable.

Policy (approved by Hassan 2026-12-10): "Selective shallow clone".  The machine
has limited fast disk and the lists contain game engines, CAD suites, office and
database stacks and OS-scale repositories whose full source would exceed 100 GB,
so:

* shallow clone (`--depth 1 --single-branch`, tags skipped) of every repo that
  fits the budget, smallest first;
* keep a hard reserve free on each target drive;
* repos whose shallow size cannot fit are recorded as `deferred` with the reason
  — nothing is silently dropped;
* every result (path, commit, size) goes to a per-batch JSON ledger and a re-run
  resumes instead of restarting.

    python scripts/clone_batch_948.py --dry-run            # list 948, C:
    python scripts/clone_batch_948.py --batch 650b         # list 650b, F: (USB)
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# per-batch target plan (measured: C: fast NTFS ~1.5 GB/s, F: USB FAT32 ~1.3 MB/s)
BATCH_PLAN = {
    # Hassan's 15 GB network volumes: K: (~4.3 MB/s) and L: (~0.8 MB/s).
    # C: is not used for clones at Hassan's instruction.
    "948": {"targets": [Path("P:/OKTIMAS_REPOS_948"), Path("Q:/OKTIMAS_REPOS_948"), Path("W:/OKTIMAS_REPOS_948"), Path("Y:/OKTIMAS_REPOS_948"), Path("Z:/OKTIMAS_REPOS_948")],
            "reserve_gb": 3.0,
            "budget_gb": {"P:/OKTIMAS_REPOS_948": 6.0, "Q:/OKTIMAS_REPOS_948": 5.0, "W:/OKTIMAS_REPOS_948": 5.0, "Y:/OKTIMAS_REPOS_948": 6.0, "Z:/OKTIMAS_REPOS_948": 5.0}},
    "650b": {"targets": [Path("P:/OKTIMAS_REPOS_650B"), Path("Q:/OKTIMAS_REPOS_650B"), Path("W:/OKTIMAS_REPOS_650B"), Path("Y:/OKTIMAS_REPOS_650B"), Path("Z:/OKTIMAS_REPOS_650B")],
             "reserve_gb": 3.0,
             "budget_gb": {"P:/OKTIMAS_REPOS_650B": 6.0, "Q:/OKTIMAS_REPOS_650B": 5.0, "W:/OKTIMAS_REPOS_650B": 5.0, "Y:/OKTIMAS_REPOS_650B": 6.0, "Z:/OKTIMAS_REPOS_650B": 5.0}},
    "168": {"targets": [Path("P:/OKTIMAS_REPOS_168"), Path("Q:/OKTIMAS_REPOS_168"), Path("W:/OKTIMAS_REPOS_168"), Path("Y:/OKTIMAS_REPOS_168"), Path("Z:/OKTIMAS_REPOS_168")],
            "reserve_gb": 3.0,
            "budget_gb": {"P:/OKTIMAS_REPOS_168": 5.0, "Q:/OKTIMAS_REPOS_168": 5.0, "W:/OKTIMAS_REPOS_168": 5.0, "Y:/OKTIMAS_REPOS_168": 5.0, "Z:/OKTIMAS_REPOS_168": 5.0}},
    "500d19": {"targets": [Path("P:/OKTIMAS_REPOS_500D19"), Path("Q:/OKTIMAS_REPOS_500D19"), Path("W:/OKTIMAS_REPOS_500D19"), Path("Y:/OKTIMAS_REPOS_500D19"), Path("Z:/OKTIMAS_REPOS_500D19")],
            "reserve_gb": 3.0,
            "budget_gb": {"P:/OKTIMAS_REPOS_500D19": 6.0, "Q:/OKTIMAS_REPOS_500D19": 5.0, "W:/OKTIMAS_REPOS_500D19": 5.0, "Y:/OKTIMAS_REPOS_500D19": 6.0, "Z:/OKTIMAS_REPOS_500D19": 5.0}},
}


# The 15 GB network volumes change drive letters between sessions (K/L -> P/Q/W/Y/Z
# -> E/Q/Y/Z).  So targets are discovered at runtime: every writable volume with
# >= 8 GB free, excluding C:, D: and F: (Hassan's instruction: never use C: or D:).
_EXCLUDE_LETTERS = {"C", "D", "F"}
_DISCOVER_FREE_GB = 8.0
_DISCOVER_BUDGET_GB = 5.0
_BATCH_TAGS = {"948": "948", "650b": "650B", "168": "168", "500d19": "500D19"}


def discover_targets(tag: str) -> list:
    out = []
    for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        if letter in _EXCLUDE_LETTERS:
            continue
        root = Path(letter + ":/")
        try:
            if not root.exists():
                continue
            if shutil.disk_usage(str(root)).free >= _DISCOVER_FREE_GB * 1e9:
                out.append(root / ("OKTIMAS_REPOS_%s" % tag))
        except Exception:
            continue
    return out


def batch_plan(batch: str) -> dict:
    tag = _BATCH_TAGS.get(batch, batch.upper())
    targets = discover_targets(tag)
    return {"targets": targets, "reserve_gb": 3.0,
            "budget_gb": {t.as_posix(): _DISCOVER_BUDGET_GB for t in targets}}


BATCH = "948"
LEDGER = ROOT / "brain" / "data" / ("empire_batch_%s_clones.json" % BATCH)
SIZE_CACHE = ROOT / "brain" / "data" / ("empire_batch_%s_sizes.json" % BATCH)
TARGETS = list(BATCH_PLAN[BATCH]["targets"])
RESERVE_GB = float(BATCH_PLAN[BATCH]["reserve_gb"])
BUDGET_GB = dict(BATCH_PLAN[BATCH]["budget_gb"])


_BATCH_MODULES = {
    "948": "brain.user_batch_948",
    "650b": "brain.user_batch_650b",
    "168": "brain.user_batch_168",
    "500d19": "brain.user_batch_500d19",
}


def _rows() -> list:
    import importlib
    mod = importlib.import_module(_BATCH_MODULES[BATCH])
    return mod.repo_rows()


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
    try:
        return json.loads(SIZE_CACHE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def fetch_size(slug: str) -> int:
    req = urllib.request.Request("https://api.github.com/repos/" + slug, headers=HEAD)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8", "replace"))
        return int(data.get("size") or 0) * 1024  # KB -> bytes
    except Exception:
        return -1


def free_bytes(path: Path) -> int:
    probe = path
    try:
        while not probe.exists() and probe != probe.parent:
            probe = probe.parent
        return shutil.disk_usage(str(probe)).free
    except Exception:
        return 0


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


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch", default="948", choices=sorted(_BATCH_TAGS),
                    help="which Hassan list to clone (default 948)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--max", type=int, default=0)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--verify", action="store_true",
                    help="check every cloned entry (dir + .git + HEAD) and update the ledger")
    args = ap.parse_args()

    global BATCH, LEDGER, SIZE_CACHE, TARGETS, RESERVE_GB, BUDGET_GB
    BATCH = args.batch
    LEDGER = ROOT / "brain" / "data" / ("empire_batch_%s_clones.json" % BATCH)
    SIZE_CACHE = ROOT / "brain" / "data" / ("empire_batch_%s_sizes.json" % BATCH)
    _plan = batch_plan(BATCH)
    TARGETS = list(_plan["targets"])
    RESERVE_GB = float(_plan["reserve_gb"])
    BUDGET_GB = dict(_plan["budget_gb"])

    cache = load_ledger()
    if args.verify:
        checked = ok = 0
        for entry in cache.values():
            if entry.get("status") != "cloned":
                continue
            checked += 1
            path = Path(str(entry.get("path", "")))
            good = path.is_dir() and (path / ".git").exists()
            head = ""
            if good:
                try:
                    head = subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"],
                                          capture_output=True, text=True,
                                          stdin=subprocess.DEVNULL).stdout.strip()
                except Exception:
                    head = ""
            good = good and bool(head)
            entry["verified"] = good
            entry["head"] = head
            if good:
                ok += 1
            else:
                entry["status"] = "broken"
                entry["reason"] = "clone directory missing or unusable"
        save_ledger(cache)
        print("verify: %d checked, %d ok, %d broken" % (checked, ok, checked - ok))
        return 0
    for entry in cache.values():
        if entry.get("status") == "deferred":
            entry["status"] = "pending"
    sizes = _sizes()
    rows = [r for r in _rows() if r["flag"] != "m"]
    # fetch missing sizes (API; cheap with a token)
    fetched = 0
    for row in rows:
        key = row["slug_lower"]
        if key in sizes:
            continue
        sizes[key] = fetch_size(row["slug"])
        fetched += 1
        if fetched % 25 == 0:
            SIZE_CACHE.write_text(json.dumps(sizes, indent=1, ensure_ascii=False), encoding="utf-8")
            print("  sized %d" % fetched, flush=True)
        time.sleep(0.15)
    SIZE_CACHE.write_text(json.dumps(sizes, indent=1, ensure_ascii=False), encoding="utf-8")

    todo = []
    for row in rows:
        key = row["slug_lower"]
        entry = cache.get(key, {})
        if entry.get("status") == "cloned":
            continue
        size = int(sizes.get(key, -1))
        todo.append((size if size > 0 else 10 ** 12, row))
    todo.sort(key=lambda item: item[0])

    plan, used = [], {}
    for target in TARGETS:
        used[target.as_posix()] = 0.0
    for size, row in todo:
        target = next((t for t in TARGETS
                       if used[t.as_posix()] + size / 1e9 <= BUDGET_GB[t.as_posix()]), None)
        if target is None:
            cache[row["slug_lower"]] = {"slug": row["slug"], "num": row["num"],
                                        "status": "deferred", "bytes": size,
                                        "reason": "budget: shallow clone does not fit D:/F: budget"}
            continue
        used[target.as_posix()] += size / 1e9
        plan.append((target, size, row))

    print("clone plan: %d repos, %.1f GB of shallow source (budget %.0f GB)" % (
        len(plan), sum(s for _, s, _ in plan) / 1e9,
        sum(BUDGET_GB.values())))
    for target, size, row in plan[:15]:
        print("  %-22s %8.1f MB  %s" % (str(target), size / 1e6, row["slug"]))
    print("  ... %d more" % max(0, len(plan) - 15))
    if args.dry_run:
        save_ledger(cache)
        return 0

    from concurrent.futures import ThreadPoolExecutor, as_completed

    env = dict(os.environ)
    env.update({"GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never",
                "GIT_ASKPASS": "echo", "GIT_SSH_COMMAND": "ssh -oBatchMode=yes"})

    def _clone_one(target: Path, size: int, row: dict) -> dict:
        dest = target / row["slug"].replace("/", "__")
        base = {"slug": row["slug"], "num": row["num"], "bytes": size}
        if dest.exists() and (dest / ".git").exists():
            return {**base, "status": "cloned", "path": str(dest), "note": "already present"}
        try:
            dest.parent.mkdir(parents=True, exist_ok=True)
        except Exception as exc:
            return {**base, "status": "deferred", "reason": "target unavailable: %s" % exc}
        cmd = ["git", "-c", "credential.helper=", "clone", "--depth", "1",
               "--single-branch", "--no-tags",
               "https://github.com/" + row["slug"] + ".git", str(dest)]
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True,
                                  stdin=subprocess.DEVNULL, env=env, timeout=900)
        except subprocess.TimeoutExpired:
            return {**base, "status": "failed", "reason": "git clone timed out after 900s"}
        if proc.returncode != 0:
            return {**base, "status": "failed",
                    "reason": (proc.stderr or "").strip()[-300:]}
        commit = ""
        try:
            commit = subprocess.run(["git", "-C", str(dest), "rev-parse", "HEAD"],
                                    capture_output=True, text=True,
                                    stdin=subprocess.DEVNULL).stdout.strip()
        except Exception:
            pass
        return {**base, "status": "cloned", "path": str(dest), "commit": commit}

    done = 0
    pending = list(plan)
    stop = False
    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        while pending and not stop:
            picked = None
            while pending:
                t0, s0, r0 = pending[0]
                if free_bytes(t0) >= RESERVE_GB * 1e9:
                    picked = pending.pop(0)
                    break
                pending.pop(0)
                cache[r0["slug_lower"]] = {"slug": r0["slug"], "num": r0["num"],
                                            "status": "deferred", "bytes": s0,
                                            "reason": "target unavailable or below reserve"}
            if picked is None:
                print("all targets below reserve or unavailable — stopping", flush=True)
                break
            batch = [picked] + pending[: max(0, args.jobs - 1)]
            pending = pending[len(batch) - 1:]
            futures = {pool.submit(_clone_one, t, s, r): (t, s, r) for t, s, r in batch}
            for fut in as_completed(futures):
                result = fut.result()
                cache[str(result["slug"]).lower()] = result
                done += 1
                if result.get("status") == "cloned":
                    print("  cloned %d (%s)" % (done, result["slug"]), flush=True)
                else:
                    print("  FAILED %s: %s" % (result["slug"],
                                               str(result.get("reason", ""))[-100:]), flush=True)
                if args.max and done >= args.max:
                    stop = True
                if done % 5 == 0:
                    save_ledger(cache)
    save_ledger(cache)
    counts: dict = {}
    for entry in cache.values():
        counts[entry.get("status", "?")] = counts.get(entry.get("status", "?"), 0) + 1
    print("ledger: %s" % json.dumps(counts))
    return 0


if __name__ == "__main__":
    sys.exit(main())
