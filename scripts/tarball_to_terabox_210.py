#!/usr/bin/env python3
"""Store Hassan's tenth list (210 rows) full source on the 1 TB TeraBox drive (T:).

Resumes exactly where the 15 GB CloudStoreX attempt stalled: git clone onto a
remote/FUSE mount writes thousands of tiny files and times out (measured >300 s
even for a 6 KB repo).  A single streamed `.tar.gz` per repo is the storage
shape those mounts can serve — the same policy the 650p / 650d / sec1000
batches already use on this drive:

    T:\\OKTIMAS_REPOS_210_SRC\\<owner>__<repo>.tar.gz

Each tarball is streamed straight from codeload (default branch HEAD) to T:,
hashed while streaming, gzip-checked, and size-verified after the write.  A
mount flap is retried (T: detaches/reattaches every few minutes); an interrupted
run resumes — a ledger entry is skipped only when the file exists on T: with the
recorded byte size.

The slug is the *canonical* upstream name (19 rows were renamed on GitHub since
Hassan pasted the list); `nums` keeps the original list numbers.

Ledger: ``brain/data/empire_batch_210_t_tarballs.json``

    python scripts/tarball_to_terabox_210.py --limit 3          # smoke test
    python scripts/tarball_to_terabox_210.py --until-done       # ride T: flaps
    python scripts/tarball_to_terabox_210.py --verify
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
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

DATA = ROOT / "brain" / "data"
LEDGER = DATA / "empire_batch_210_t_tarballs.json"
URL_CHECK = DATA / "empire_batch_210_url_check.json"
ROOT_T = r"T:\OKTIMAS_REPOS_210_SRC"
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
        "policy": "one exact codeload tarball per repo (canonical slug), streamed "
                  "to T:, gzip+size verified, mount-flap retried, resumable",
        "rows": rows,
    }
    tmp = LEDGER.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, indent=1, ensure_ascii=False, sort_keys=True),
                   encoding="utf-8")
    tmp.replace(LEDGER)


def _api_sizes() -> dict:
    """num -> size_kb from the live GitHub check (the status file has 0 for old rows)."""
    try:
        data = json.loads(URL_CHECK.read_text(encoding="utf-8"))
        out = {}
        for k, v in (data.get("rows") or {}).items():
            if isinstance(v, dict):
                out[int(k)] = int(v.get("size_kb") or 0)
        return out
    except Exception:
        return {}


def queue() -> list[dict]:
    """One entry per unique canonical repo, smallest first."""
    from brain import user_batch_210 as ub

    sizes = _api_sizes()
    groups: dict[str, dict] = {}
    for r in ub.repo_rows():
        slug = str(r.get("canonical") or r.get("listed_as") or "").strip()
        if not slug or "/" not in slug:
            continue
        key = slug.lower()
        g = groups.setdefault(key, {"slug": slug, "nums": [], "listed_as": [],
                                    "size_kb": 0})
        g["nums"].append(r["num"])
        if r.get("listed_as") and r["listed_as"] not in g["listed_as"]:
            g["listed_as"].append(r["listed_as"])
        g["size_kb"] = max(g["size_kb"], sizes.get(r["num"], 0),
                           int(r.get("size_kb") or 0))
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
    """Wait for the flapping TeraBox mount to come back (and create our folder)."""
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
        time.sleep(1.0)
        if not os.path.exists(remote):
            raise IOError("file vanished after write")
        got = os.path.getsize(remote)
        if got != total:
            raise IOError("size mismatch %d != %d" % (got, total))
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


def run_pass(rows: list[dict], ledger: dict, args, started: float) -> tuple[int, int, int]:
    """One pass over the queue.  Returns (uploaded, failed, skipped)."""
    done = failed = skipped = 0
    for row in rows:
        if args.max_seconds and time.time() - started > args.max_seconds:
            print("max-seconds reached — stopping burst cleanly, progress saved", flush=True)
            break
        slug = row["slug"]
        key = slug.lower()
        prior = ledger.get(key) or ledger.get(slug) or {}
        if prior.get("state") == "uploaded":
            # only trust the ledger entry when T: answers and the file checks out
            if not wait_for_t(args.wait_seconds):
                print("T: mount down for %ds — stopping burst cleanly; re-run to resume"
                      % args.wait_seconds, flush=True)
                break
            good, _ = verify_remote(prior.get("path", ""), int(prior.get("bytes") or 0))
            if good:
                skipped += 1
                continue
        if args.limit and (done + failed) >= args.limit:
            break
        if not wait_for_t(args.wait_seconds):
            print("T: mount down for %ds — stopping burst cleanly; re-run to resume"
                  % args.wait_seconds, flush=True)
            break
        try:
            free_gb = shutil.disk_usage("T:/").free / (1024 ** 3)
        except Exception as exc:  # mount detached between wait and stat
            print("T: disk_usage failed (%s) — mount detached; stopping burst cleanly"
                  % type(exc).__name__, flush=True)
            break
        if free_gb < args.min_free_gb:
            print("T: free %.2f GB below floor — stopping" % free_gb, flush=True)
            break

        remote = Path(ROOT_T) / remote_name(slug)
        t0 = time.time()
        nbytes = 0
        sha = ""
        err = ""
        for attempt in range(3):
            if not wait_for_t(30):
                err = "T: mount not reachable"
                continue
            deadline = time.time() + args.per_repo_timeout
            nbytes, sha, err = stream_tarball(slug, remote, deadline)
            if nbytes:
                break
            time.sleep(2 + attempt * 3)
        elapsed = round(time.time() - t0, 1)

        if nbytes:
            ledger[key] = {
                "slug": slug, "nums": row["nums"], "listed_as": row.get("listed_as", []),
                "state": "uploaded", "path": str(remote), "bytes": nbytes,
                "sha256": sha, "size_mb": round(nbytes / (1024 ** 2), 2),
                "size_kb_github": row["size_kb"], "seconds": elapsed, "at": now(),
            }
            done += 1
            print("  %-45s uploaded %8.2f MB %7.1fs" % (slug, nbytes / (1024 ** 2), elapsed),
                  flush=True)
        else:
            ledger[key] = {
                "slug": slug, "nums": row["nums"], "listed_as": row.get("listed_as", []),
                "state": "failed", "path": str(remote),
                "size_kb_github": row["size_kb"], "why": err,
                "seconds": elapsed, "at": now(),
            }
            failed += 1
            print("  %-45s FAILED %s" % (slug, err[:90]), flush=True)
        save_ledger(ledger)
    return done, failed, skipped


def pending(rows: list[dict], ledger: dict) -> int:
    """Repos still to upload.

    While T: is detached, a ledger-`uploaded` row counts as done (it was
    size-verified when written); once T: answers, the file itself is re-checked
    so a vanished or truncated file is retried.
    """
    t_up = t_ready()
    n = 0
    for row in rows:
        rec = ledger.get(row["slug"].lower()) or ledger.get(row["slug"]) or {}
        if rec.get("state") == "uploaded":
            if not t_up:
                continue
            good, _ = verify_remote(rec.get("path", ""), int(rec.get("bytes") or 0))
            if good:
                continue
        n += 1
    return n


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-seconds", type=int, default=1800,
                    help="soft budget for one burst (0 = unlimited)")
    ap.add_argument("--per-repo-timeout", type=int, default=300)
    ap.add_argument("--wait-seconds", type=int, default=300,
                    help="how long to wait for a flapping T: mount before giving up")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--min-free-gb", type=float, default=2.0)
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--until-done", action="store_true",
                    help="keep retrying bursts until every repo is on T: (or --max-hours)")
    ap.add_argument("--max-hours", type=float, default=6.0)
    args = ap.parse_args()

    ledger = load_ledger()
    rows = queue()

    if args.verify:
        ok = bad = 0
        for key, rec in sorted(ledger.items()):
            if rec.get("state") != "uploaded":
                continue
            good, why = verify_remote(rec.get("path", ""), int(rec.get("bytes") or 0))
            if good:
                ok += 1
            else:
                bad += 1
                print("  bad:", rec.get("slug"), rec.get("path"), why)
        missing = [r["slug"] for r in rows
                   if (ledger.get(r["slug"].lower()) or {}).get("state") != "uploaded"]
        print("verified %d ok · %d bad · %d never uploaded (queue %d)"
              % (ok, bad, len(missing), len(rows)))
        for s in missing[:20]:
            print("  pending:", s)
        return 0 if bad == 0 and not missing else 1

    hard_deadline = time.time() + args.max_hours * 3600 if args.until_done else None
    print("T root: %s | queue %d unique repos | ledger rows %d | pending %d"
          % (ROOT_T, len(rows), len(ledger), pending(rows, ledger)), flush=True)
    if not wait_for_t(30):
        print("T: mount not reachable — stopping cleanly", flush=True)
        return 1

    bursts = 0
    while True:
        bursts += 1
        started = time.time()
        done, failed, skipped = run_pass(rows, ledger, args, started)
        save_ledger(ledger)
        left = pending(rows, ledger)
        print("burst %d done · uploaded %d · failed %d · skipped %d · pending %d"
              % (bursts, done, failed, skipped, left), flush=True)
        if left == 0 or not args.until_done:
            break
        if hard_deadline and time.time() > hard_deadline:
            print("max-hours reached — stopping; re-run to resume", flush=True)
            break
        # mount down / no progress: wait for T: to flap back, then retry
        if done == 0 and failed == 0:
            if not wait_for_t(args.wait_seconds):
                print("T: still down — stopping; re-run to resume", flush=True)
                break
        time.sleep(5)

    counts: dict[str, int] = {}
    for rec in ledger.values():
        counts[rec.get("state", "?")] = counts.get(rec.get("state", "?"), 0) + 1
    print("final · ledger %s · pending %d" % (counts, pending(rows, ledger)), flush=True)
    return 0 if pending(rows, ledger) == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
