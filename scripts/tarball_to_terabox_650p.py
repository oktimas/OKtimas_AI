#!/usr/bin/env python3
"""Store Hassan's "-pro" list (650p) full source on the 1 TB TeraBox drive (T:).

Measured 2026-12-23: C: has ~0.3 GB free, D: ~1.2 GB, E: ~1.0 GB while T: has
~1.0 TB free.  Git clone onto remote drives is unreliable, but one exact
upstream tarball per repo works — the same policy the 650d and sec1000 batches
already use on this drive:

    T:\\OKTIMAS_REPOS_650P\\<owner>__<repo>.tar.gz

Each tarball is streamed straight from codeload to T: (no local temp: the local
disks are nearly full), hashed while streaming, gzip-checked, and size-verified
after the write.  A mount flap is retried; an interrupted run resumes (a ledger
entry is skipped only when the file exists on T: with the recorded byte size).

Ledger: ``brain/data/empire_batch_650p_t_tarballs.json``

    python scripts/tarball_to_terabox_650p.py --limit 5          # smoke test
    python scripts/tarball_to_terabox_650p.py --max-seconds 1800 # burst, resumable
    python scripts/tarball_to_terabox_650p.py --verify
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

DATA = ROOT / "brain" / "data"
LEDGER = DATA / "empire_batch_650p_t_tarballs.json"
ROOT_T = r"T:\OKTIMAS_REPOS_650P"
USER_AGENT = "oktimas-repo-sync"
CHUNK = 512 * 1024


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def load_ledger() -> dict:
    if LEDGER.exists():
        try:
            return json.loads(LEDGER.read_text(encoding="utf-8")).get("rows", {})
        except Exception:
            return {}
    return {}


def save_ledger(rows: dict) -> None:
    payload = {
        "generated_at": now(),
        "root": ROOT_T,
        "policy": "one exact codeload tarball per repo, streamed to T:, "
                  "gzip+size verified, mount-flap retried, resumable",
        "rows": rows,
    }
    tmp = LEDGER.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, indent=1, ensure_ascii=False, sort_keys=True),
                   encoding="utf-8")
    tmp.replace(LEDGER)


def queue() -> list[dict]:
    """One entry per unique repo slug (642), smallest first."""
    from brain import user_batch_650p as ub
    groups: dict[str, dict] = {}
    for r in ub.repo_rows():
        key = r["slug"].lower()
        g = groups.setdefault(key, {"slug": r["slug"], "nums": [],
                                    "size_kb": int(r.get("size_kb") or 0)})
        g["nums"].append(r["num"])
        g["size_kb"] = max(g["size_kb"], int(r.get("size_kb") or 0))
    rows = list(groups.values())
    for r in rows:
        r["nums"].sort()
    rows.sort(key=lambda r: (r["size_kb"] or 10 ** 9, r["nums"][0]))
    return rows


def t_ready() -> bool:
    try:
        return os.path.isdir("T:/")
    except Exception:
        return False


def wait_for_t(max_wait: int = 40) -> bool:
    deadline = time.time() + max_wait
    while time.time() < deadline:
        if t_ready():
            try:
                os.makedirs(ROOT_T, exist_ok=True)
            except Exception:
                pass
            if os.path.isdir(ROOT_T):
                return True
        time.sleep(3)
    return False

def probe_t(settle: float = 2.0) -> bool:
    """Write a tiny probe file to T: and confirm it survives the remote sync."""
    try:
        os.makedirs(ROOT_T, exist_ok=True)
        p = os.path.join(ROOT_T, "_probe_tmp.bin")
        with open(p, "wb") as fh:
            fh.write(b"ok")
        time.sleep(settle)
        if not os.path.exists(p) or os.path.getsize(p) != 2:
            return False
        os.remove(p)
        return True
    except Exception:
        return False


def remote_name(slug: str) -> str:
    owner, _, repo = slug.partition("/")
    return "%s__%s.tar.gz" % (owner, repo)


def stream_tarball(slug: str, remote: Path, deadline: float) -> tuple[int, str, str]:
    """Stream codeload HEAD tarball directly to T:, hashing + verifying.

    Returns (bytes_written, sha256_hex, error).  On failure the partial file is
    removed (best effort); the caller retries.
    """
    url = "https://codeload.github.com/%s/tar.gz/HEAD" % slug
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT,
                                               "Accept": "application/gzip, */*"})
    total = 0
    sha = hashlib.sha256()
    magic_ok = False
    try:
        with urllib.request.urlopen(req, timeout=120) as resp, open(remote, "wb") as fh:
            first = True
            while True:
                if time.time() > deadline:
                    raise TimeoutError("deadline exceeded")
                chunk = resp.read(CHUNK)
                if not chunk:
                    break
                if first:
                    magic_ok = chunk[:2] == b"\x1f\x8b"
                    first = False
                sha.update(chunk)
                fh.write(chunk)
                total += len(chunk)
            fh.flush()
            os.fsync(fh.fileno())
        if total == 0:
            raise ValueError("empty tarball")
        if not magic_ok:
            raise ValueError("not gzip data")
        time.sleep(0.5)
        if not os.path.exists(remote):
            raise IOError("file vanished after write")
        got = os.path.getsize(remote)
        if got != total:
            raise IOError("size mismatch %d != %d" % (got, total))
        time.sleep(1.0)
        if not os.path.exists(remote):
            raise IOError("file vanished after settle")
        got2 = os.path.getsize(remote)
        if got2 != total:
            raise IOError("size changed %d != %d" % (got2, total))
        return total, sha.hexdigest(), ""
    except Exception as exc:  # noqa: BLE001
        try:
            if os.path.exists(remote):
                os.remove(remote)
        except Exception:
            pass
        return 0, "", "%s: %s" % (type(exc).__name__, str(exc)[:160])


def verify_remote(path: str, bytes_expected: int) -> tuple[bool, str]:
    try:
        if not os.path.exists(path):
            return False, "missing"
        got = os.path.getsize(path)
        if got != bytes_expected:
            return False, "size %d != %d" % (got, bytes_expected)
        with open(path, "rb") as fh:
            if fh.read(2) != b"\x1f\x8b":
                return False, "not gzip"
        return True, ""
    except Exception as exc:  # noqa: BLE001
        return False, "%s: %s" % (type(exc).__name__, str(exc)[:100])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-seconds", type=int, default=1800,
                    help="soft time budget for this run (0 = unlimited)")
    ap.add_argument("--per-repo-timeout", type=int, default=300)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=3,
                    help="concurrent tarballs streamed to T: at once")
    ap.add_argument("--min-free-gb", type=float, default=2.0)
    ap.add_argument("--wait-mount", type=int, default=300,
                    help="seconds to wait for a flapping TeraBox mount before stopping")
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()

    ledger = load_ledger()
    rows = queue()

    if args.verify:
        ok = bad = 0
        for slug, rec in sorted(ledger.items()):
            if rec.get("state") != "uploaded":
                continue
            good, why = verify_remote(rec.get("path", ""), int(rec.get("bytes") or 0))
            if good:
                ok += 1
            else:
                bad += 1
                print("  bad:", slug, rec.get("path"), why)
        print("verified %d ok · %d bad" % (ok, bad))
        return 0 if bad == 0 else 1

    started = time.time()
    done = failed = skipped = 0
    print("T root: %s | queue %d unique repos | ledger rows %d | workers %d"
          % (ROOT_T, len(rows), len(ledger), args.workers), flush=True)
    if not wait_for_t(args.wait_mount):
        print("T: mount not reachable after %ds — stopping cleanly" % args.wait_mount,
              flush=True)
        return 1

    # Resume: an uploaded entry whose file is still intact on T: is skipped.
    todo = []
    for row in rows:
        prior = ledger.get(row["slug"], {})
        if prior.get("state") == "uploaded":
            good, _ = verify_remote(prior.get("path", ""), int(prior.get("bytes") or 0))
            if good:
                skipped += 1
                continue
        todo.append(row)
    print("resume: %d already on T:, %d to do" % (skipped, len(todo)), flush=True)

    def process_row(row: dict) -> dict:
        slug = row["slug"]
        remote = Path(ROOT_T) / remote_name(slug)
        t0 = time.time()
        nbytes = 0
        sha = ""
        err = ""
        for attempt in range(3):
            if not wait_for_t(60):
                err = "T: mount not reachable"
                time.sleep(5)
                continue
            deadline = time.time() + args.per_repo_timeout
            nbytes, sha, err = stream_tarball(slug, remote, deadline)
            if nbytes:
                break
            time.sleep(5 + attempt * 5)
        return {"row": row, "path": str(remote), "bytes": nbytes, "sha": sha,
                "err": err, "elapsed": round(time.time() - t0, 1)}

    idx = 0
    while idx < len(todo):
        if args.max_seconds and time.time() - started > args.max_seconds:
            print("max-seconds reached — stopping cleanly, progress saved", flush=True)
            break
        if not wait_for_t(args.wait_mount):
            print("T: mount down for %ds — stopping cleanly; re-run to resume"
                  % args.wait_mount, flush=True)
            break
        try:
            free_gb = shutil.disk_usage("T:/").free / (1024 ** 3)
        except Exception:
            free_gb = 0.0
        if free_gb < args.min_free_gb:
            print("T: free %.2f GB below floor — stopping" % free_gb, flush=True)
            break

        remaining_limit = (args.limit - (done + failed)) if args.limit else None
        if remaining_limit is not None and remaining_limit <= 0:
            break
        n = args.workers if remaining_limit is None else min(args.workers, remaining_limit)
        batch = todo[idx: idx + n]
        idx += len(batch)
        with ThreadPoolExecutor(max_workers=len(batch)) as pool:
            results = list(pool.map(process_row, batch))

        for res in results:
            row = res["row"]
            slug = row["slug"]
            nbytes = res["bytes"]
            if nbytes:
                ledger[slug] = {
                    "slug": slug, "nums": row["nums"], "state": "uploaded",
                    "path": res["path"], "bytes": nbytes, "sha256": res["sha"],
                    "size_mb": round(nbytes / (1024 ** 2), 2),
                    "size_kb_github": row["size_kb"],
                    "seconds": res["elapsed"], "at": now(),
                }
                done += 1
                print("  %-45s uploaded %8.2f MB %7.1fs"
                      % (slug, nbytes / (1024 ** 2), res["elapsed"]), flush=True)
            else:
                ledger[slug] = {
                    "slug": slug, "nums": row["nums"], "state": "failed",
                    "path": res["path"], "size_kb_github": row["size_kb"],
                    "why": res["err"], "seconds": res["elapsed"], "at": now(),
                }
                failed += 1
                print("  %-45s FAILED %s" % (slug, res["err"][:90]), flush=True)
        save_ledger(ledger)

        # If every row in the batch failed, the mount itself is likely unstable
        # (files written then vanished / WinError 995).  Probe T: and wait for it
        # to recover instead of marking the rest of the list failed.
        if results and all(not r["bytes"] for r in results):
            healthy = False
            deadline = time.time() + args.wait_mount
            while time.time() < deadline:
                if wait_for_t(30) and probe_t(2.0):
                    healthy = True
                    break
                time.sleep(5)
            if healthy:
                print("T: mount recovered — continuing", flush=True)
                continue
            print("T: mount unstable for %ds — stopping cleanly; re-run to resume"
                  % args.wait_mount, flush=True)
            break

    save_ledger(ledger)
    counts: dict[str, int] = {}
    for rec in ledger.values():
        counts[rec.get("state", "?")] = counts.get(rec.get("state", "?"), 0) + 1
    print("burst done · uploaded %d · failed %d · skipped %d · ledger %s"
          % (done, failed, skipped, counts), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
