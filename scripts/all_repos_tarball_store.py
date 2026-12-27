# -*- coding: utf-8 -*-
"""Store full source of every non-cloned repo on the 15 GB CloudStore drives.

Why tarballs?
    git clone on the rclone/CloudStore FUSE mount fails (no atomic-rename
    semantics / stale .git locks), and extracting a repo tree = thousands of
    small writes that drop the mount. But ONE .tar.gz per repo writes fine
    (measured: 31 MB in ~10 s). So each repo is stored as a single archive.

Targets
    repo_cards.json: metadata-only cards that are not unavailable (no full clone
    yet). Resumable: anything already in the ledger (sha256 + bytes) is skipped.

Writes
    <drive>:\\OKTIMAS_TARBALLS\\<owner>__<repo>.tar.gz
    docs/ALL_TARBALLS.json  (slug -> file, store, bytes, sha256, fetched_at)

Usage
    python scripts/all_repos_tarball_store.py --limit 0        # all remaining
    python scripts/all_repos_tarball_store.py --limit 50
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CARDS = ROOT / "brain" / "data" / "repo_cards.json"
LEDGER = ROOT / "docs" / "ALL_TARBALLS.json"
STORE_NAME = "OKTIMAS_TARBALLS"
MIN_FREE_GB = 1.2
DRIVE_LETTERS = "PQRSTUVWXYZGHIJKLMNO"


def drive_free_gb(letter: str) -> float:
    try:
        return shutil.disk_usage(letter + ":\\").free / (1024 ** 3)
    except OSError:
        return 0.0


def drive_total_gb(letter: str) -> float:
    try:
        return shutil.disk_usage(letter + ":\\").total / (1024 ** 3)
    except OSError:
        return 0.0


def pick_store() -> Path | None:
    """Best cloud drive: prefer 15GB CloudStore volumes with most free space."""
    best = None
    for letter in DRIVE_LETTERS:
        total = drive_total_gb(letter)
        if total <= 0:
            continue
        free = drive_free_gb(letter)
        if free < MIN_FREE_GB:
            continue
        cloud = 1 if 14.0 <= total <= 15.6 else 0
        score = (cloud, free)
        if best is None or score > best[0]:
            best = (score, letter)
    if not best:
        return None
    return Path("%s:/%s" % (best[1], STORE_NAME))


def load_ledger() -> dict:
    try:
        return json.loads(LEDGER.read_text(encoding="utf-8"))
    except Exception:
        return {}


def save_ledger(ledger: dict) -> None:
    tmp = str(LEDGER) + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(ledger, fh, indent=1)
    os.replace(tmp, LEDGER)


def fetch_tarball(slug: str, timeout: int = 120):
    """Try main, then master on codeload; return (status, bytes)."""
    owner, _, repo = slug.partition("/")
    last = 0
    for branch in ("main", "master"):
        url = "https://codeload.github.com/%s/%s/tar.gz/refs/heads/%s" % (
            owner, repo, branch)
        req = urllib.request.Request(
            url, headers={"User-Agent": "oktimas-tarball-store",
                          "Accept": "application/gzip, */*"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = resp.read()
                if data[:2] == b"\x1f\x8b":
                    return resp.status, data
                last = resp.status
        except urllib.error.HTTPError as exc:
            last = exc.code
        except Exception:
            last = 0
    return last, b""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    cards = json.loads(CARDS.read_text(encoding="utf-8"))
    ledger = load_ledger()
    targets = []
    for slug, rec in sorted(cards.items()):
        if rec.get("present") or rec.get("unavailable"):
            continue
        if not rec.get("metadata_only"):
            continue
        if slug in ledger and ledger[slug].get("file"):
            continue
        targets.append(slug)
    print("targets: %d | ledger done: %d" % (len(targets), len(ledger)), flush=True)
    if args.limit:
        targets = targets[: args.limit]
    if not targets:
        return 0

    store = pick_store()
    print("store:", store, flush=True)
    ok = fail = 0
    total_bytes = 0
    for i, slug in enumerate(targets, 1):
        if store is None or drive_free_gb(store.drive[0]) < MIN_FREE_GB:
            store = pick_store()
            if store is None:
                print("no cloud drive with space left — stopping at %d" % i)
                break
        try:
            store.mkdir(parents=True, exist_ok=True)
        except OSError:
            store = pick_store()
            if store is None:
                break
            continue
        name = slug.replace("/", "__") + ".tar.gz"
        path = store / name
        if path.is_file():
            try:
                data = path.read_bytes()
                ledger[slug] = {"file": name, "store": str(store), "bytes": len(data),
                                "sha256": hashlib.sha256(data).hexdigest(),
                                "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                                            time.gmtime())}
                ok += 1
                continue
            except OSError:
                pass
        status, body = fetch_tarball(slug)
        if status == 200 and body[:2] == b"\x1f\x8b":
            try:
                path.write_bytes(body)
            except OSError:
                store = pick_store()
                fail += 1
                continue
            ledger[slug] = {"file": name, "store": str(store), "bytes": len(body),
                            "sha256": hashlib.sha256(body).hexdigest(),
                            "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                                        time.gmtime())}
            ok += 1
            total_bytes += len(body)
        else:
            ledger[slug] = {"error": "http %s" % status,
                            "tried_at": time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                                      time.gmtime())}
            fail += 1
        if i % 10 == 0:
            save_ledger(ledger)
            free = drive_free_gb(store.drive[0]) if store else 0
            print("  %d/%d ok=%d fail=%d MB=%.1f free=%.1f"
                  % (i, len(targets), ok, fail, total_bytes / 1048576, free),
                  flush=True)
    save_ledger(ledger)
    print("done ok=%d fail=%d MB=%.1f" % (ok, fail, total_bytes / 1048576))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
