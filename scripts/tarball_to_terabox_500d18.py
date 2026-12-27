#!/usr/bin/env python3
"""Store Hassan's 500-row list (500d18) on the 1 TB TeraBox drive (T:).

Why tarballs: T: is a TeraBox rclone mount with ``--vfs-cache-mode off`` —
extracting a repo into thousands of tiny files there is unreliable and git
clone cannot run on it.  ONE exact upstream snapshot archive per repo writes
fine and extracts on demand:

    T:\\OKTIMAS_REPOS_500D18\\<owner>__<repo>.tar.gz
    tar -xzf "T:\\OKTIMAS_REPOS_500D18\\owner__repo.tar.gz" -C <dest>

Source of truth: brain/data/empire_user_list_500_2026-12-18.txt (500 rows,
never renumbered).  A row whose archive already exists anywhere on T:
(OKTIMAS_REPOS_500D18, OKTIMAS_SNAPSHOTS, OKTIMAS_TARBALLS, OKTIMAS_REPOS)
is linked instead of re-uploaded.

Ledger: brain/data/empire_batch_500d18_t_tarballs.json (resumable).
Every upload is size-verified; mount flaps are retried; failures are recorded
with the measured reason and retried on the next run.

Run:
    python scripts/tarball_to_terabox_500d18.py --limit 5      # smoke
    python scripts/tarball_to_terabox_500d18.py                # all pending
    python scripts/tarball_to_terabox_500d18.py --verify
"""
from __future__ import annotations

import argparse
import gzip
import json
import os
import sys
import tempfile
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "brain" / "data"
LIST_FILE = DATA / "empire_user_list_500_2026-12-18.txt"
AUDIT_GLOB = "_b*_500d18_audit.json"
LEDGER = DATA / "empire_batch_500d18_t_tarballs.json"
ROOT_T = r"T:\OKTIMAS_REPOS_500D18"
SHARED_DIRS = [
    r"T:\OKTIMAS_SNAPSHOTS",
    r"T:\OKTIMAS_TARBALLS",
    r"T:\OKTIMAS_REPOS",
    r"T:\OKTIMAS_REPOS_SEC1000",
]
USER_AGENT = "oktimas-500d18-tarballs"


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
        "policy": "one exact codeload tarball per repo on the 1 TB TeraBox drive, "
                  "size-verified, mount-flap retried, resumable",
        "rows": rows,
    }
    tmp = LEDGER.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, indent=1, ensure_ascii=False, sort_keys=True),
                   encoding="utf-8")
    tmp.replace(LEDGER)


def parse_list() -> dict[int, str]:
    rows: dict[int, str] = {}
    for line in LIST_FILE.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        p = line.split("|")
        if len(p) >= 2 and p[0].strip().isdigit():
            rows[int(p[0].strip())] = p[1].strip()
    return rows


def audit_sizes() -> dict[str, int]:
    """slug -> GitHub-reported size_kb (from per-batch audit caches)."""
    sizes: dict[str, int] = {}
    for path in sorted(DATA.glob(AUDIT_GLOB)):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        for row in data:
            api = row.get("api") or {}
            if row.get("slug") and api.get("ok"):
                sizes[str(row["slug"]).lower()] = int(api.get("size_kb") or 0)
    return sizes


def existing_on_t() -> dict[str, str]:
    """Archive base-name (lower) -> full path for archives already on T:."""
    found: dict[str, str] = {}
    for folder in [ROOT_T] + SHARED_DIRS:
        try:
            for name in os.listdir(folder):
                low = name.lower()
                if low.endswith(".tar.gz"):
                    base = low[: -len(".tar.gz")]
                elif low.endswith(".tgz"):
                    base = low[: -len(".tgz")]
                else:
                    continue
                found.setdefault(base, os.path.join(folder, name))
        except Exception:
            continue
    return found


def t_ready() -> bool:
    try:
        return os.path.isdir(ROOT_T) or os.path.isdir(r"T:\\")
    except Exception:
        return False


def wait_for_t(max_wait: int = 90) -> bool:
    """Wait for the flapping TeraBox mount to come back."""
    deadline = time.time() + max_wait
    while time.time() < deadline:
        if t_ready():
            try:
                os.makedirs(ROOT_T, exist_ok=True)
                return True
            except Exception:
                pass
        time.sleep(3)
    return False


def download_tarball(slug: str, deadline: float, max_bytes: int) -> tuple[Path | None, int, str]:
    """Download the exact upstream default-branch tarball to a local temp file."""
    urls = [
        "https://codeload.github.com/%s/tar.gz/HEAD" % slug,
        "https://codeload.github.com/%s/tar.gz/refs/heads/main" % slug,
        "https://codeload.github.com/%s/tar.gz/refs/heads/master" % slug,
    ]
    last = ""
    tmp = Path(tempfile.mkstemp(suffix=".tgz")[1])
    for url in urls:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=45) as resp, open(tmp, "wb") as fh:
                total = 0
                while True:
                    if time.time() > deadline:
                        return None, 0, "download timeout"
                    chunk = resp.read(256 * 1024)
                    if not chunk:
                        break
                    total += len(chunk)
                    if total > max_bytes:
                        fh.close()
                        return None, total, "too_large>%dMB" % (max_bytes // (1024 * 1024))
                    fh.write(chunk)
            if total == 0:
                last = "empty tarball"
                continue
            return tmp, total, ""
        except urllib.error.HTTPError as exc:
            last = "http_%s" % exc.code
        except Exception as exc:  # noqa: BLE001
            last = "%s: %s" % (type(exc).__name__, str(exc)[:100])
    try:
        tmp.unlink()
    except OSError:
        pass
    return None, 0, last


def write_t_verified(local: Path, remote: Path, deadline: float, attempts: int = 4) -> tuple[bool, str]:
    """Write one file to T: and verify its exact size (retries mount flaps)."""
    size = local.stat().st_size
    last = ""
    for attempt in range(attempts):
        if time.time() > deadline:
            return False, "write timeout"
        if not wait_for_t(45):
            last = "T: mount not reachable"
            continue
        try:
            os.makedirs(ROOT_T, exist_ok=True)
            with open(local, "rb") as src, open(remote, "wb") as dst:
                while True:
                    if time.time() > deadline:
                        raise TimeoutError("write timeout")
                    chunk = src.read(1024 * 1024)
                    if not chunk:
                        break
                    dst.write(chunk)
            time.sleep(1.5)
            if not os.path.exists(remote):
                last = "file vanished after write"
                continue
            got = os.path.getsize(remote)
            if got == size:
                return True, ""
            last = "size mismatch %d != %d" % (got, size)
        except Exception as exc:  # noqa: BLE001
            last = "%s: %s" % (type(exc).__name__, str(exc)[:120])
        time.sleep(2 + attempt * 2)
    return False, last


def archive_ok(path: Path) -> bool:
    """Cheap structural check: gzip header + first tar block readable."""
    try:
        with gzip.open(path, "rb") as fh:
            head = fh.read(1024)
        return len(head) >= 512
    except Exception:
        return False


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--max-seconds", type=int, default=1800,
                    help="stop cleanly after this many seconds (0 = unlimited)")
    ap.add_argument("--per-repo-timeout", type=int, default=300)
    ap.add_argument("--max-bytes", type=int, default=1_000_000_000,
                    help="skip single archives bigger than this (default 1 GB)")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--include-done", action="store_true",
                    help="ignore ledger state and re-check every row")
    args = ap.parse_args(argv)

    ledger = load_ledger()
    rows = parse_list()
    sizes = audit_sizes()

    if args.verify:
        ok = bad = 0
        for num, row in sorted(ledger.items(), key=lambda kv: int(kv[0])):
            if row.get("state") not in ("uploaded", "present_elsewhere"):
                continue
            p = row.get("path", "")
            good = False
            try:
                if row.get("state") == "uploaded":
                    good = os.path.exists(p) and os.path.getsize(p) == row.get("bytes")
                else:
                    good = os.path.exists(p)
                if good:
                    good = archive_ok(Path(p))
            except Exception:
                good = False
            if good:
                ok += 1
            else:
                bad += 1
                print("  bad:", row.get("slug"), p)
        print("verified %d · bad %d" % (ok, bad))
        return 0 if not bad else 1

    existing = existing_on_t()
    print("T root: %s · shared dirs scanned: %d archives" % (ROOT_T, len(existing)), flush=True)

    # small first: quick wins, giant repos late cannot block the run
    order = sorted(rows.items(), key=lambda kv: (sizes.get(kv[1].lower()) or 10 ** 9, kv[0]))
    started = time.time()
    done = linked = failed = skipped = 0
    print("queue: %d repos · ledger: %d" % (len(order), len(ledger)), flush=True)

    for num, slug in order:
        if args.max_seconds and time.time() - started > args.max_seconds:
            print("max-seconds reached — stopping cleanly, progress saved", flush=True)
            break
        if args.limit and (done + linked + failed) >= args.limit:
            break
        key = str(num)
        prior = ledger.get(key, {})
        base = "%s__%s" % tuple(slug.split("/", 1))
        remote = Path(ROOT_T) / (base + ".tar.gz")

        if prior.get("state") == "uploaded" and os.path.exists(prior.get("path", "")):
            skipped += 1
            continue
        if prior.get("state") == "present_elsewhere" and os.path.exists(prior.get("path", "")):
            skipped += 1
            continue
        if not args.include_done and prior.get("state") == "too_large":
            skipped += 1
            continue

        # present elsewhere on T:? link instead of re-uploading
        hit = existing.get(base.lower())
        if hit and os.path.getsize(hit) > 0:
            ledger[key] = {"num": num, "slug": slug, "state": "present_elsewhere",
                           "path": hit, "at": now()}
            linked += 1
            print("  %-45s linked (already on T:)" % slug, flush=True)
            save_ledger(ledger)
            continue

        if not wait_for_t(60):
            print("T: mount down for 60s — stopping cleanly; re-run to resume", flush=True)
            break
        deadline = time.time() + args.per_repo_timeout
        t0 = time.time()
        tmp, nbytes, err = download_tarball(slug, deadline, args.max_bytes)
        if tmp is None:
            if err.startswith("too_large"):
                ledger[key] = {"num": num, "slug": slug, "state": "too_large",
                               "bytes": nbytes, "why": err, "at": now()}
                print("  %-45s SKIP too large (%s)" % (slug, err), flush=True)
            else:
                ledger[key] = {"num": num, "slug": slug, "state": "failed", "path": "",
                               "why": "download: " + err, "at": now()}
                failed += 1
                print("  %-45s FAILED(dl) %s" % (slug, err[:70]), flush=True)
            save_ledger(ledger)
            continue
        ok, werr = write_t_verified(tmp, remote, deadline)
        try:
            tmp.unlink()
        except OSError:
            pass
        elapsed = round(time.time() - t0, 1)
        if ok:
            ledger[key] = {"num": num, "slug": slug, "state": "uploaded",
                           "path": str(remote), "bytes": nbytes,
                           "size_mb": round(nbytes / (1024 ** 2), 2),
                           "seconds": elapsed, "at": now()}
            done += 1
            print("  %-45s uploaded %7.2f MB %6.1fs" % (slug, nbytes / (1024 ** 2), elapsed),
                  flush=True)
        else:
            ledger[key] = {"num": num, "slug": slug, "state": "failed", "path": str(remote),
                           "bytes": nbytes, "why": werr, "seconds": elapsed, "at": now()}
            failed += 1
            print("  %-45s FAILED    %7.2f MB %6.1fs %s" % (
                slug, nbytes / (1024 ** 2), elapsed, werr[:70]), flush=True)
        save_ledger(ledger)

    counts: dict[str, int] = {}
    for r in ledger.values():
        counts[r.get("state")] = counts.get(r.get("state"), 0) + 1
    print("burst done · uploaded %d · linked %d · failed %d · skipped %d · ledger %s"
          % (done, linked, failed, skipped, counts), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
