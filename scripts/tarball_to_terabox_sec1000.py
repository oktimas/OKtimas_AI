#!/usr/bin/env python3
"""Copy Hassan's twelfth list (sec1000) onto the 1 TB TeraBox drive (T:).

Measured reality (2026-12-23):

* T: is a TeraBox rclone mount (``--vfs-cache-mode off``, upload capped ~4 MB/s).
  Extracting a repo into thousands of tiny files there is unreliable (I/O aborted,
  directory listings stale), but writing ONE tarball file per repo works.
* E: USB (30 GB) already holds 141 extracted snapshots; the rest of the list
  (~140 GB) does not fit on E:/C:/D:.  T: has ~1 TB free.

So each repo is stored as one exact upstream snapshot archive:

    T:\\OKTIMAS_REPOS_SEC1000\\<owner>__<repo>.tar.gz

Ledger: ``brain/data/empire_batch_sec1000_t_tarballs.json`` (resumable).
Every upload is size-verified; mount flaps are retried; a repo that cannot be
uploaded in this burst is recorded ``failed`` with the measured reason and tried
again on the next run.

Run:
    python scripts/tarball_to_terabox_sec1000.py --max-seconds 240
    python scripts/tarball_to_terabox_sec1000.py --verify
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tempfile
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
DATA = ROOT / "brain" / "data"
LEDGER = DATA / "empire_batch_sec1000_t_tarballs.json"
ROOT_T = r"T:\OKTIMAS_REPOS_SEC1000"
USER_AGENT = "oktimas-repo-sync"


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
    payload = {"generated_at": now(),
               "root": ROOT_T,
               "policy": "one exact codeload tarball per repo, size-verified, "
                         "mount-flap retried, resumable",
               "rows": rows}
    tmp = LEDGER.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, indent=1, ensure_ascii=False, sort_keys=True),
                   encoding="utf-8")
    tmp.replace(LEDGER)


def queue() -> list[dict]:
    from brain import user_batch_sec1000 as ub
    rows = [{"num": r["num"], "slug": r["slug"], "size_kb": r.get("size_kb", 0)}
            for r in ub.repo_rows()]
    rows.sort(key=lambda r: (r["size_kb"] or 10 ** 9, r["num"]))
    return rows


def t_ready() -> bool:
    try:
        return os.path.isdir(ROOT_T)
    except Exception:
        return False


def wait_for_t(max_wait: int = 40) -> bool:
    """Wait for the flapping TeraBox mount to come back (and create our folder)."""
    deadline = time.time() + max_wait
    while time.time() < deadline:
        if t_ready():
            return True
        time.sleep(3)
    return False


def stream_upload(slug: str, remote: Path, deadline: float, attempts: int = 3) -> tuple[bool, str, int]:
    """Stream the codeload tarball straight into the T: file (no local temp).

    Needed because C: ran out of space while parallel downloads were staged in
    %TEMP% (2026-12-23).  The HTTP body is copied chunk-by-chunk into the T:
    file and the final size is verified against the byte count / Content-Length.
    """
    url = "https://codeload.github.com/%s/tar.gz/HEAD" % slug
    last = ""
    for attempt in range(attempts):
        if time.time() > deadline:
            return False, "upload timeout", 0
        if not wait_for_t(20):
            last = "T: mount not reachable"
            continue
        total = 0
        expected = None
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=45) as resp:
                cl = resp.headers.get("Content-Length")
                expected = int(cl) if cl and cl.isdigit() else None
                with open(remote, "wb") as dst:
                    while True:
                        if time.time() > deadline:
                            raise TimeoutError("stream timeout")
                        chunk = resp.read(256 * 1024)
                        if not chunk:
                            break
                        dst.write(chunk)
                        total += len(chunk)
            time.sleep(1.5)
            if not os.path.exists(remote):
                last = "file vanished after write"
                continue
            got = os.path.getsize(remote)
            if got == total and total > 0 and (expected is None or total == expected):
                return True, "", total
            last = "size mismatch streamed %s != remote %s" % (total, got)
        except Exception as exc:  # noqa: BLE001
            last = "%s: %s" % (type(exc).__name__, str(exc)[:120])
            try:
                if remote.exists():
                    os.remove(remote)
            except Exception:
                pass
        time.sleep(2 + attempt * 2)
    return False, last, 0


def download_tarball(slug: str, deadline: float) -> tuple[Path | None, int, str]:
    """Download https://codeload.github.com/<slug>/tar.gz/HEAD to a local temp file."""
    url = "https://codeload.github.com/%s/tar.gz/HEAD" % slug
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    tmp = Path(tempfile.mkstemp(suffix=".tgz")[1])
    try:
        with urllib.request.urlopen(req, timeout=45) as resp, open(tmp, "wb") as fh:
            while True:
                if time.time() > deadline:
                    try:
                        tmp.unlink()
                    except OSError:
                        pass
                    return None, 0, "download timeout"
                chunk = resp.read(256 * 1024)
                if not chunk:
                    break
                fh.write(chunk)
        size = tmp.stat().st_size
        if size == 0:
            return None, 0, "empty tarball"
        return tmp, size, ""
    except Exception as exc:  # noqa: BLE001
        try:
            tmp.unlink()
        except OSError:
            pass
        return None, 0, "%s: %s" % (type(exc).__name__, str(exc)[:140])


def write_t_verified(local: Path, remote: Path, deadline: float, attempts: int = 3) -> tuple[bool, str]:
    """Write one tarball to T: and verify its size (retries mount flaps)."""
    size = local.stat().st_size
    last = ""
    for attempt in range(attempts):
        if time.time() > deadline:
            return False, "write timeout"
        if not wait_for_t(20):
            last = "T: mount not reachable"
            continue
        try:
            with open(local, "rb") as src, open(remote, "wb") as dst:
                while True:
                    if time.time() > deadline:
                        raise TimeoutError("write timeout")
                    chunk = src.read(1024 * 1024)
                    if not chunk:
                        break
                    dst.write(chunk)
            # let the mount settle, then verify presence + size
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


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-seconds", type=int, default=240)
    ap.add_argument("--per-repo-timeout", type=int, default=60)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()

    ledger = load_ledger()
    rows = queue()

    if args.verify:
        ok = bad = 0
        for num, row in ledger.items():
            if row.get("state") != "uploaded":
                continue
            p = row.get("path", "")
            try:
                if os.path.exists(p) and os.path.getsize(p) == row.get("bytes"):
                    ok += 1
                else:
                    bad += 1
                    print("  bad:", row.get("slug"), p)
            except Exception:
                bad += 1
        print("verified %d · bad %d" % (ok, bad))
        return 0 if not bad else 1

    started = time.time()
    done = failed = 0
    print("T root: %s · queue %d repos" % (ROOT_T, len(rows)), flush=True)

    for row in rows:
        if time.time() - started > args.max_seconds:
            print("max-seconds reached — stopping cleanly, progress saved", flush=True)
            break
        num = str(row["num"])
        prior = ledger.get(num, {})
        if prior.get("state") == "uploaded" and os.path.exists(prior.get("path", "")):
            continue
        if args.limit and (done + failed) >= args.limit:
            break
        if not wait_for_t(30):
            print("T: mount down for 30s — stopping cleanly; re-run to resume", flush=True)
            break
        try:
            os.makedirs(ROOT_T, exist_ok=True)
        except Exception:
            pass
        deadline = time.time() + args.per_repo_timeout
        t0 = time.time()
        tmp, nbytes, err = download_tarball(row["slug"], deadline)
        if tmp is None:
            ledger[num] = {"slug": row["slug"], "state": "failed", "path": "",
                           "why": "download: " + err, "at": now()}
            failed += 1
            print("  %-45s FAILED(dl) %s" % (row["slug"], err[:70]), flush=True)
            save_ledger(ledger)
            continue
        remote = Path(ROOT_T) / ("%s__%s.tar.gz" % tuple(row["slug"].split("/", 1)))
        ok, werr = write_t_verified(tmp, remote, deadline)
        try:
            tmp.unlink()
        except OSError:
            pass
        elapsed = round(time.time() - t0, 1)
        if ok:
            ledger[num] = {"slug": row["slug"], "state": "uploaded", "path": str(remote),
                           "bytes": nbytes, "size_mb": round(nbytes / (1024 ** 2), 2),
                           "seconds": elapsed, "at": now()}
            done += 1
            print("  %-45s uploaded %7.2f MB %6.1fs" % (row["slug"], nbytes / (1024 ** 2), elapsed),
                  flush=True)
        else:
            ledger[num] = {"slug": row["slug"], "state": "failed", "path": str(remote),
                           "bytes": nbytes, "why": werr, "seconds": elapsed, "at": now()}
            failed += 1
            print("  %-45s FAILED    %7.2f MB %6.1fs %s" % (
                row["slug"], nbytes / (1024 ** 2), elapsed, werr[:70]), flush=True)
        save_ledger(ledger)

    counts: dict[str, int] = {}
    for r in ledger.values():
        counts[r.get("state")] = counts.get(r.get("state"), 0) + 1
    print("burst done · uploaded %d · failed %d · ledger states %s" % (done, failed, counts))
    return 0


if __name__ == "__main__":
    sys.exit(main())
