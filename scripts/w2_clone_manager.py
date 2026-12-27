# -*- coding: utf-8 -*-
"""Resumable, disk-aware clone manager for Hassan's 500d20 list.

- Smallest repos first (maximises number of real clones inside the space we have).
- Writes ONLY to dedicated folders:
      <15GB drive>:\\OKTIMAS_REPOS_500D20      (all mounted 15 GB cloud drives)
      E:\\OKTIMAS_REPOS_500D20                 (fallback local 30 GB drive)
  Existing clones in other known roots (D:\\OKTIMAS_REPOS, E:\\OKTIMAS_REPOS,
  E:\\OKTIMAS_REPOS_500D19, project external dirs) are credited, never moved.
- Each repo: git clone --depth 1 --single-branch --no-tags --filter=blob:limit=1m
  with LFS skipped, per-repo timeout, partial dir cleaned on failure.
- Ledger: brain/data/empire_batch_500d20_clones.json (atomic, incremental).
- Stop file: brain/data/_w2_clone.stop
- If no writable destination remains, waits (watch-minutes) for a 15 GB drive to
  remount, then exits with an honest `deferred` list.

Usage: python -u scripts/w2_clone_manager.py [--timeout 300] [--min-free-gb 1.2]
       [--watch-minutes 240] [--limit N]
"""
from __future__ import annotations

import argparse
import ctypes
import importlib.util
import json
import os
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

RES = ROOT / "brain" / "data" / "empire_lesson_500d20_resolution.json"
LEDGER = ROOT / "brain" / "data" / "empire_batch_500d20_clones.json"
STOP = ROOT / "brain" / "data" / "_w2_clone.stop"
LOG = ROOT / "brain" / "data" / "_w2_clone_manager.log"
TAG = "OKTIMAS_REPOS_500D20"

# read-only detection roots (existing clones are credited, never written)
READ_ROOTS = [
    r"D:\OKTIMAS_REPOS",
    r"E:\OKTIMAS_REPOS",
    r"E:\OKTIMAS_REPOS_500D19",
    r"D:\OKTIMAS_GALAXY\repos",
    r"F:\OKTIMAS_REPOS",
    r"S:\OKTIMAS_GALAXY\repos",
    str(ROOT / "external"),
    str(ROOT / "external_clones"),
]


def _load_clone_mod():
    spec = importlib.util.spec_from_file_location("clone_multi_dest", ROOT / "scripts" / "clone_multi_dest.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod


CM = _load_clone_mod()


def _log(msg: str) -> None:
    line = "%s %s" % (time.strftime("%Y-%m-%d %H:%M:%S"), msg)
    print(line, flush=True)
    try:
        with open(LOG, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    except Exception:
        pass


def _drives() -> dict:
    """letter -> (free_gb, total_gb) for mounted fixed/network drives."""
    out = {}
    try:
        mask = ctypes.windll.kernel32.GetLogicalDrives()
        for i in range(26):
            if mask & (1 << i):
                letter = chr(65 + i)
                root = letter + ":\\"
                free = ctypes.c_ulonglong(0)
                total = ctypes.c_ulonglong(0)
                ok = ctypes.windll.kernel32.GetDiskFreeSpaceExW(
                    ctypes.c_wchar_p(root), ctypes.byref(free), ctypes.byref(total), None)
                if ok:
                    out[letter] = (free.value / 1024 ** 3, total.value / 1024 ** 3)
    except Exception:
        pass
    return out


def _crypto(tmp: Path) -> None:
    tmp.write_text("", encoding="utf-8")


def _atomic_ledger(payload: dict) -> None:
    tmp = LEDGER.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, LEDGER)


def _dest_roots(drives: dict) -> tuple[list[str], list[str]]:
    """Return (write roots for 15GB drives, fallback roots on E)."""
    cloud = []
    for letter, (free, total) in sorted(drives.items()):
        if letter in ("C", "D", "E", "F"):
            continue
        if 10.0 <= total <= 20.0:  # 15 GB cloud drives
            cloud.append("%s:\\%s" % (letter, TAG))
    fallback = []
    if "E" in drives and drives["E"][0] > 1.2:
        fallback.append("E:\\" + TAG)
    return cloud, fallback


def _free_gb(path: str) -> float:
    drive = os.path.splitdrive(path)[0] + "\\"
    try:
        return shutil.disk_usage(drive).free / (1024 ** 3)
    except Exception:
        return 0.0


def _existing_dir(slug: str, roots: list[str], cache: dict[str, set]) -> str:
    name = CM.dir_name(slug)
    for root in roots:
        if root not in cache:
            try:
                cache[root] = set(os.listdir(root)) if os.path.isdir(root) else set()
            except OSError:
                cache[root] = set()
        if name in cache[root]:
            cand = os.path.join(root, name)
            if CM.is_cloned(Path(cand)):
                return cand
    return ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--min-free-gb", type=float, default=1.2)
    ap.add_argument("--watch-minutes", type=float, default=240)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--blob-limit", default="1m")
    args = ap.parse_args()

    res = json.loads(RES.read_text(encoding="utf-8"))
    rows = []
    for r in res:
        m = r.get("meta") or {}
        rows.append({"num": int(r["num"]), "slug": r["resolved"], "size_kb": int(m.get("size_kb") or 0)})
    rows.sort(key=lambda x: (x["size_kb"], x["num"]))
    total = len(rows)

    drives = _drives()
    read_roots = list(READ_ROOTS) + ["%s:\\%s" % (l, TAG) for l in drives if l not in ("C", "D", "E", "F")]
    cache: dict[str, set] = {}
    state: dict[str, dict] = {}
    for row in rows:
        hit = _existing_dir(row["slug"], read_roots, cache)
        state[row["slug"]] = {"num": row["num"], "slug": row["slug"], "size_kb": row["size_kb"],
                              "status": "existing" if hit else "pending", "dest": hit, "path": hit}

    def save(extra: dict | None = None) -> dict:
        counts: dict[str, int] = {}
        for v in state.values():
            counts[v["status"]] = counts.get(v["status"], 0) + 1
        payload = {"list": "500d20", "generated": time.strftime("%Y-%m-%dT%H:%M:%S"),
                   "total": total, "summary": counts, "blob_limit": args.blob_limit,
                   "destinations": {k: round(v[0], 2) for k, v in _drives().items()},
                   "repos": sorted(state.values(), key=lambda x: x["num"])}
        if extra:
            payload.update(extra)
        _atomic_ledger(payload)
        return payload

    _log("start: total=%d existing=%d" % (
        total, sum(1 for v in state.values() if v["status"] == "existing")))
    save()
    started = time.time()
    watch_deadline = started + args.watch_minutes * 60
    attempted = 0
    last_capacity = ""

    while True:
        if STOP.exists():
            _log("stop file present — exiting cleanly")
            break
        progress = False
        drives = _drives()
        cloud, fallback = _dest_roots(drives)
        want = [r for r in rows if state[r["slug"]]["status"] == "pending"]
        if not want:
            break
        if args.limit and attempted >= args.limit:
            break

        # pick writable destinations: 15 GB drives first (largest free), E fallback
        candidates = []
        for root in cloud:
            free = _free_gb(root)
            if free > args.min_free_gb:
                candidates.append((free, root, "15gb-cloud"))
        if not candidates:
            for root in fallback:
                free = _free_gb(root)
                if free > args.min_free_gb:
                    candidates.append((free, root, "local-E"))
        candidates.sort(reverse=True)
        if not candidates:
            cap = " ".join("%s:%.1fGB" % (k, v[0]) for k, v in sorted(drives.items()))
            if cap != last_capacity:
                _log("no writable drive with >%.1fGB free | %s" % (args.min_free_gb, cap))
                last_capacity = cap
            if time.time() >= watch_deadline:
                _log("watch deadline reached — deferring remaining %d" % len(want))
                for r in want:
                    state[r["slug"]].update(status="deferred",
                                            reason="koi 15GB drive mounted nahi / jagah nahi")
                break
            time.sleep(60)
            continue

        for row in want:
            if STOP.exists():
                break
            if args.limit and attempted >= args.limit:
                break
            slug = row["slug"]
            # refresh candidates each repo (space changes)
            drives = _drives()
            cloud, fallback = _dest_roots(drives)
            cands = []
            for root in cloud:
                free = _free_gb(root)
                if free > args.min_free_gb:
                    cands.append((free, root, "15gb-cloud"))
            if not cands:
                for root in fallback:
                    free = _free_gb(root)
                    if free > args.min_free_gb:
                        cands.append((free, root, "local-E"))
            if not cands:
                break
            cands.sort(reverse=True)
            free, root, kind = cands[0]
            # size guard: don't start a repo whose reported size risks filling the drive
            est_gb = row["size_kb"] / 1024 / 1024
            need = max(args.min_free_gb, min(4.0, est_gb * 0.35 + 0.3))
            if free < need:
                # try next candidate
                alt = [c for c in cands[1:] if c[0] >= need]
                if not alt:
                    _log("skip %s for now: free %.2fGB < need %.2fGB (reported %.2fGB)" % (
                        slug, free, need, est_gb))
                    state[slug]["skipped_once"] = True
                    continue
                free, root, kind = alt[0]
            dest = Path(root)
            try:
                dest.mkdir(parents=True, exist_ok=True)
            except OSError as exc:
                _log("mkdir failed %s: %s" % (root, exc))
                continue
            attempted += 1
            _log("[%d/%d] clone %s (%.1fMB) -> %s (%.1fGB free)" % (
                attempted, len(want), slug, est_gb * 1024, root, free))
            res_row = CM.clone_one(slug, dest, args.timeout, args.blob_limit)
            status = res_row.get("status")
            rec = state[slug]
            if status == "cloned":
                target = os.path.join(root, CM.dir_name(slug))
                rec.update(status="cloned", dest=root, path=target, seconds=res_row.get("seconds"),
                           storage=kind)
                _log("   cloned in %ss" % res_row.get("seconds"))
            else:
                rec.update(status=status or "failed", reason=str(res_row.get("error", ""))[:180],
                           seconds=res_row.get("seconds"))
                _log("   %s: %s" % (status, str(res_row.get("error", ""))[:120]))
            progress = True
            if attempted % 3 == 0:
                save({"in_progress": True})
        save({"in_progress": True})
        if not progress:
            # nothing attempted this pass (e.g. all skipped by need guard): wait or defer
            if time.time() >= watch_deadline:
                break
            time.sleep(60)
            # if skipped due to need guard on all drives, mark deferred after deadline only

    # final ledger: anything pending/deferred
    for v in state.values():
        if v["status"] == "pending":
            v["status"] = "deferred"
            v.setdefault("reason", "space/wait budget khatam ya drive mounted nahi")
    payload = save({"finished": time.strftime("%Y-%m-%dT%H:%M:%S")})
    _log("done: " + json.dumps(payload["summary"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
