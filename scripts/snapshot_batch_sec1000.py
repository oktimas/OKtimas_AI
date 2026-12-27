#!/usr/bin/env python3
"""Mount-aware, resumable copy of Hassan's twelfth list (sec1000) onto the
CloudDrive (Google Drive) mounts, because no local disk has the room.

Reality this script is built around (all measured on this machine):

* the list is ~140.7 GB on GitHub; C:/D: are small and must stay untouched;
* the 15 GB drives are `CloudDriveX` Google-Drive **mounts** that appear and
  disappear while you work (K: was alive, then gone, then alive again), and git
  itself does not work on them (`fatal: 'origin' does not appear to be a git
  repository` — the mount does not give git read-after-write for its own .git);
* a shallow blobless git clone of one small repo took 250-344 s and then failed.

So the copy has two methods per repo, best first:

    1. git        shallow + blobless + sparse clone (used when the mount behaves)
    2. snapshot   codeload tarball streamed straight into the mount (files only,
                  no .git) — works because it only writes

Every row records its method, byte count, mount and time in
`brain/data/empire_batch_sec1000_clones.json`; a row that cannot be copied is
`deferred`/`failed` with the measured reason.  Re-run to resume.

    python scripts/snapshot_batch_sec1000.py --plan
    python scripts/snapshot_batch_sec1000.py --limit 20 --per-repo-timeout 180
    python scripts/snapshot_batch_sec1000.py --verify
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tarfile
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
DATA = ROOT / "brain" / "data"
LEDGER = DATA / "empire_batch_sec1000_clones.json"
_LEDGER = LEDGER          # overridable with --ledger (sharded runs write separate files)
LIST_ID = "sec1000"

# every CloudDrive mount this machine has shown, most free first at runtime
MOUNTS = ["K:", "L:", "H:", "V:", "W:", "X:", "Y:", "Z:", "S:", "T:", "U:", "I:", "P:", "N:", "G:"]
SUBDIR = "OKTIMAS_SEC1000"
MIN_FREE_MB = 1536         # always leave ~1.5 GB on the USB so it never fills to 0
USER_AGENT = "oktimas-repo-sync"


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def load_ledger() -> dict:
    if _LEDGER.exists():
        return json.loads(_LEDGER.read_text(encoding="utf-8")).get("rows", {})
    return {}


def save_ledger(rows: dict, extra: dict | None = None) -> None:
    payload = {"generated_at": now(),
               "policy": "git shallow/blobless first, codeload snapshot fallback, "
                         "mount health checked per repo, resumable",
               **(extra or {}), "rows": rows}
    tmp = _LEDGER.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, indent=1, ensure_ascii=False, sort_keys=True),
                   encoding="utf-8")
    tmp.replace(_LEDGER)


def alive_mounts(min_free_mb: int = MIN_FREE_MB) -> list[tuple[str, float]]:
    """(root, free_mb) for every currently reachable mount with room left."""
    out = []
    for letter in MOUNTS:
        base = Path(letter + "\\")
        try:
            if not base.exists():
                continue
            free = shutil.disk_usage(str(base)).free
        except Exception:
            continue
        free_mb = free / (1024 ** 2)
        if free_mb >= min_free_mb:
            out.append((letter, free_mb))
    out.sort(key=lambda t: -t[1])
    return out


def queue() -> list[dict]:
    from brain import user_batch_sec1000 as ub
    rows = [{"num": r["num"], "slug": r["slug"], "size_kb": r.get("size_kb", 0),
             "branch": ""} for r in ub.repo_rows()]
    rows.sort(key=lambda r: (r["size_kb"] or 10 ** 9, r["num"]))
    return rows


def repo_dir(letter: str, slug: str) -> Path:
    owner, _, repo = slug.partition("/")
    return Path(letter + "\\") / SUBDIR / ("%s__%s" % (owner, repo))


def _run(cmd: list[str], timeout: int) -> tuple[int, str]:
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return proc.returncode, (proc.stdout + proc.stderr).strip()
    except subprocess.TimeoutExpired:
        return 124, "timeout after %ss" % timeout
    except Exception as exc:  # noqa: BLE001
        return 1, str(exc)


def count_files(path: Path) -> int:
    try:
        return sum(1 for p in path.rglob("*") if p.is_file())
    except Exception:
        return 0


def git_clone(slug: str, target: Path, timeout: int) -> tuple[bool, str]:
    code, out = _run(["git", "clone", "--depth", "1", "--filter=blob:none", "--sparse",
                      "https://github.com/%s" % slug, str(target)], timeout)
    if code != 0:
        shutil.rmtree(target, ignore_errors=True)
        return False, out.splitlines()[-1][:200] if out else "git failed"
    head_code, head = _run(["git", "-C", str(target), "rev-parse", "--short", "HEAD"], 90)
    return True, head if head_code == 0 else ""


def snapshot(slug: str, target: Path, timeout: int) -> tuple[bool, str, int]:
    """Download the default-branch tarball to a temp file, then extract it.

    Streaming tarfile extraction (`mode="r|gz"`) hit `StreamError: seeking
    backwards is not allowed` on some repos, so the download goes to a temp file
    first and extraction runs from a real file.  No .git is created.
    Returns (ok, note, tarball_bytes).
    """
    import tempfile

    url = "https://codeload.github.com/%s/tar.gz/HEAD" % slug
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    deadline = time.time() + timeout
    tmp: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".tgz") as fh:
            tmp = Path(fh.name)
            with urllib.request.urlopen(req, timeout=60) as resp:
                while True:
                    if time.time() > deadline:
                        return False, "snapshot timeout", 0
                    chunk = resp.read(256 * 1024)
                    if not chunk:
                        break
                    fh.write(chunk)
        nbytes = tmp.stat().st_size
        if nbytes == 0:
            return False, "empty tarball", 0
        target.mkdir(parents=True, exist_ok=True)
        with tarfile.open(tmp, mode="r:gz") as tar:
            for member in tar:
                if time.time() > deadline:
                    shutil.rmtree(target, ignore_errors=True)
                    return False, "snapshot timeout", nbytes
                # strip the "<repo>-<sha>/" prefix
                parts = member.name.split("/", 1)
                member.name = parts[1] if len(parts) > 1 else ""
                if not member.name:
                    continue
                try:
                    tar.extract(member, str(target), filter="data")
                except Exception:  # noqa: BLE001 - skip a weird member, keep the repo
                    continue
    except Exception as exc:  # noqa: BLE001
        shutil.rmtree(target, ignore_errors=True)
        return False, "%s: %s" % (type(exc).__name__, str(exc)[:160]), 0
    finally:
        if tmp is not None:
            try:
                tmp.unlink()
            except OSError:
                pass
    # Cheap non-empty check: rglob on a slow USB over a big repo can take
    # minutes, so just look at the top level here (--verify does the full count).
    try:
        return any(target.iterdir()), "snapshot", nbytes
    except Exception:
        shutil.rmtree(target, ignore_errors=True)
        return False, "snapshot produced no files", nbytes


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--per-repo-timeout", type=int, default=180)
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--method", choices=["auto", "git", "snapshot"], default="auto")
    ap.add_argument("--root", default="",
                    help="explicit target root (e.g. E:\\OKTIMAS_REPOS_SEC1000); "
                         "when empty, the freest live CloudDrive mount is used")
    ap.add_argument("--ledger", default="",
                    help="ledger JSON path override (used by parallel shard runs)")
    ap.add_argument("--shard", default="",
                    help="i/n — process only rows whose queue index %% n == i")
    ap.add_argument("--max-seconds", type=int, default=0,
                    help="stop cleanly after this many seconds (0 = no limit)")
    ap.add_argument("--budget-mb", type=float, default=0,
                    help="self-tracked byte budget for this worker; avoids the slow "
                         "shutil.disk_usage call on the USB drive")
    args = ap.parse_args()
    loop_started = time.time()

    global _LEDGER
    if args.ledger:
        _LEDGER = Path(args.ledger)
    ledger = load_ledger()
    rows = queue()
    if args.shard:
        i, n = (int(x) for x in args.shard.split("/", 1))
        rows = [r for k, r in enumerate(rows) if k % n == i]
    total_gb = sum(r["size_kb"] for r in rows) / 1024 / 1024
    explicit_root = Path(args.root) if args.root else None
    budget_left: float | None = None
    if args.budget_mb:
        all_q = queue()
        size_by_num = {str(r["num"]): (r["size_kb"] or 0) for r in all_q}
        used_mb = sum(size_by_num.get(str(n), 0) / 1024
                      for n, v in ledger.items() if v.get("state") in ("snapshot", "cloned"))
        budget_left = max(0.0, args.budget_mb - used_mb)
        mounts = [(str(explicit_root), args.budget_mb)] if explicit_root is not None else []
        print("budget %.0f MB · ledger used %.0f MB · left %.0f MB"
              % (args.budget_mb, used_mb, budget_left))
    elif explicit_root is not None:
        mounts = [(str(explicit_root), shutil.disk_usage(str(explicit_root)).free / (1024 ** 2))]
    else:
        mounts = alive_mounts()
    print("queue %d repos · full size %.1f GB" % (len(rows), total_gb))
    print("targets: %s" % (", ".join("%s(%.1f GB)" % (m, f / 1024) for m, f in mounts) or "NONE"))

    if args.plan:
        for row in rows[:20]:
            print("  %-45s %8.1f MB" % (row["slug"], (row["size_kb"] or 0) / 1024))
        return 0

    if args.verify:
        good = bad = 0
        for num, row in ledger.items():
            if row.get("state") not in ("cloned", "snapshot"):
                continue
            path = Path(row.get("path", ""))
            if path.exists() and count_files(path) > 0:
                good += 1
            else:
                bad += 1
                print("  missing: %s (%s)" % (row.get("slug"), path))
        print("verified %d · missing %d" % (good, bad))
        return 0 if not bad else 1

    done = 0
    for row in rows:
        if args.max_seconds and time.time() - loop_started > args.max_seconds:
            print("max-seconds reached — stopping cleanly, progress saved")
            break
        num = str(row["num"])
        prior = ledger.get(num, {})
        if prior.get("state") in ("cloned", "snapshot"):
            p = str(prior.get("path", ""))
            if explicit_root is not None:
                # Trust the ledger when the recorded path is under the current
                # root — a Path.exists() per row on the slow E: USB was costing
                # ~1 s per completed row and starved the burst.  Full check is
                # what `--verify` is for.
                if p.lower().startswith(str(explicit_root).lower()):
                    continue
            elif Path(p).exists():
                continue
        if args.limit and done >= args.limit:
            break
        if budget_left is not None:
            mounts = [(str(explicit_root), budget_left)] if budget_left >= 0 else []
        elif explicit_root is not None:
            try:
                free_mb = shutil.disk_usage(str(explicit_root)).free / (1024 ** 2)
            except Exception:
                free_mb = 0
            mounts = [(str(explicit_root), free_mb)] if free_mb >= MIN_FREE_MB else []
        else:
            mounts = alive_mounts()
        if not mounts:
            print("no target alive right now (or budget exhausted) — stopping cleanly")
            ledger[num] = {"slug": row["slug"], "state": "deferred", "path": "",
                           "why": "no writable target / budget at this moment",
                           "at": now()}
            break
        letter, free_mb = mounts[0]
        need_mb = (row["size_kb"] or 0) / 1024
        remaining_ok = budget_left if budget_left is not None else free_mb - MIN_FREE_MB
        if need_mb > remaining_ok:
            ledger[num] = {"slug": row["slug"], "state": "deferred", "path": "",
                           "size_mb": round(need_mb, 1),
                           "why": "does not fit: %.0f MB left on %s" % (remaining_ok, letter),
                           "at": now()}
            continue
        target = (explicit_root / ("%s__%s" % tuple(row["slug"].split("/", 1)))
                  if explicit_root is not None else repo_dir(letter, row["slug"]))
        try:
            has_files = target.exists() and any(target.iterdir())
        except OSError:
            has_files = False
        if has_files:
            ledger[num] = {"slug": row["slug"], "state": "snapshot", "path": str(target),
                           "mount": letter, "files": 0,
                           "seconds": 0.0, "at": now(), "note": "already on disk"}
            done += 1
            print("  %-45s on-disk   %6.1fs %s" % (row["slug"], 0.0, letter))
            save_ledger(ledger, {"last_mounts": [m for m, _ in mounts]})
            continue
        started = time.time()
        ok, note = False, ""
        nbytes = 0
        if args.method in ("auto", "git"):
            ok, note = git_clone(row["slug"], target, args.per_repo_timeout)
        if not ok and args.method in ("auto", "snapshot"):
            ok, note, nbytes = snapshot(row["slug"], target, args.per_repo_timeout)
        elapsed = round(time.time() - started, 1)
        if ok:
            state = "cloned" if note and not note.startswith("snapshot") else "snapshot"
            ledger[num] = {"slug": row["slug"], "state": state, "path": str(target),
                           "mount": letter, "files": 0,
                           "tarball_mb": round(nbytes / (1024 ** 2), 2),
                           "head": note if state == "cloned" else "",
                           "seconds": elapsed, "at": now()}
            done += 1
            if budget_left is not None:
                budget_left -= (nbytes / (1024 ** 2)) if nbytes else need_mb
            print("  %-45s %-9s %6.1fs %s" % (row["slug"], state, elapsed, letter))
            save_ledger(ledger, {"last_mounts": [m for m, _ in mounts]})
        else:
            ledger[num] = {"slug": row["slug"], "state": "failed", "path": str(target),
                           "mount": letter, "why": note, "seconds": elapsed, "at": now()}
            print("  %-45s FAILED    %6.1fs %s" % (row["slug"], elapsed, note[:80]))

    _extra = {"last_mounts": [m for m, _ in mounts]} if explicit_root is not None else \
        {"last_mounts": [m for m, _ in alive_mounts()]}
    save_ledger(ledger, _extra)
    counts = {}
    for r in ledger.values():
        counts[r.get("state")] = counts.get(r.get("state"), 0) + 1
    print("ledger states: %s" % counts)
    return 0


if __name__ == "__main__":
    sys.exit(main())
