#!/usr/bin/env python
"""Tarball store — full source on the 15 GB CloudStore drives, single file per repo.

Why
---
Measured 2026-12-19: `git clone` onto a rclone/CloudStore mount fails after a
couple of minutes (`could not lock config file … File exists`, stale `.git/*.lock`)
because the mount does not give git the atomic-rename semantics it needs.
But a *single* file write is fast there (10.5 MB zip in 3.9 s measured).

So a repo is stored the way the mount likes: ONE `.tar.gz` per repo, downloaded
from GitHub's codeload endpoint. brain.repo911_core reads README/LICENSE and the
root file list straight out of the tarball (`tarfile`), so no extraction (and no
1100 small cloud writes) is needed.

Writes
------
    <store>/<slug>.tar.gz                 the archive
    docs/repo911/TARBALLS.json            manifest (number, slug, bytes, sha256, path)

Usage
-----
    python scripts/repo911_tarball_store.py --pick-store     # best 15 GB drive
    python scripts/repo911_tarball_store.py --tier A --limit 20
    python scripts/repo911_tarball_store.py --tier A         # all tier A (resumable)
    python scripts/repo911_tarball_store.py --only 17,64
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs" / "repo911"
MANIFEST = DOCS / "MANIFEST.json"
UPSTREAM = DOCS / "UPSTREAM.json"
PLAN = DOCS / "CLONE_PLAN.json"
LEDGER = DOCS / "TARBALLS.json"
ENV = ROOT / ".env"
STORE_NAME = "OKTIMAS_TARBALLS"
OLD = 12 * 60 * 60  # tarballs are cached; re-fetch if older than 12h on --refresh


def token() -> str:
    if not ENV.is_file():
        return ""
    for line in ENV.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.strip().startswith("GITHUB_TOKEN="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def _existing_store() -> Path | None:
    """A store that already has files (drive letters shift; don't start a new one)."""
    for letter in "DEFGHIJKLMNOPQRSTUVWXYZ":
        p = Path(f"{letter}:/{STORE_NAME}")
        try:
            if p.is_dir() and shutil.disk_usage(str(p)).free > 2 * 1024 ** 3:
                return p
        except OSError:
            continue
    return None


def _big_volume() -> Path | None:
    """A >=500 GB volume (the 1 TB TeraBox drive) if mounted with real space.

    Hassan 2026-12-23: "ab jo karna hai 1 TB wale folder me karna" — so this is
    checked before anything else.
    """
    for letter in "TUVWXYZQRSTPONMLKJIHGFED":
        root = Path(f"{letter}:/")
        try:
            if not root.is_dir():
                continue
            usage = shutil.disk_usage(str(root))
        except OSError:
            continue
        if usage.total / (1024 ** 3) >= 500 and usage.free > 2 * 1024 ** 3:
            return Path(f"{letter}:/{STORE_NAME}")
    return None


def pick_store() -> Path:
    """Pick a mounted store.

    Order: env override → the 1 TB volume (Hassan's instruction) → an existing
    store to resume → 15 GB CloudStore → any non-system volume with space.
    """
    import os
    env = os.environ.get("OKTIMAS_REPO911_TARBALL_ROOT")
    if env:
        return Path(env)
    big = _big_volume()
    if big is not None:
        return big
    existing = _existing_store()
    if existing is not None:
        return existing
    best: tuple[tuple[int, float], str] | None = None
    for letter in "DEFGHIJKLMNOPQRSTUVWXYZ":
        root = Path(f"{letter}:/")
        try:
            if not root.is_dir():
                continue
            usage = shutil.disk_usage(str(root))
        except OSError:
            continue
        total_gb = usage.total / (1024 ** 3)
        free_gb = usage.free / (1024 ** 3)
        if free_gb < 2.0 or total_gb < 14:
            continue
        cloud = 1 if 14.5 <= total_gb <= 15.5 else 0
        score = (cloud, free_gb)
        if best is None or score > best[0]:
            best = (score, letter)
    if best is None:
        raise SystemExit("no volume with >=14 GB total and >=2 GB free is mounted")
    return Path(f"{best[1]}:/{STORE_NAME}")


def fetch_tarball(owner: str, repo: str, branch: str, tok: str,
                  timeout: int = 120) -> tuple[int, bytes, dict]:
    url = (f"https://codeload.github.com/{owner}/{repo}/tar.gz/refs/heads/{branch}"
           if branch else f"https://api.github.com/repos/{owner}/{repo}/tarball")
    headers = {
        "Accept": "application/gzip, application/octet-stream;q=0.9, */*;q=0.8",
        "User-Agent": "oktimas-repo911-tarballs",
    }
    if tok:
        headers["Authorization"] = f"Bearer {tok}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read(), dict(resp.headers)
    except urllib.error.HTTPError as exc:
        return exc.code, b"", dict(exc.headers or {})
    except Exception as exc:  # noqa: BLE001
        return 0, str(exc).encode()[:200], {}


def _any_store_file(slug: str) -> Path | None:
    """Existing tarball for this slug in ANY store (don't re-download on resume)."""
    for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        candidate = Path(f"{letter}:/{STORE_NAME}/{slug}.tar.gz")
        try:
            if candidate.is_file():
                return candidate
        except OSError:
            continue
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tier", default="A", help="A / A,B / all")
    ap.add_argument("--only", default="")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--store", default="")
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("--min-free-gb", type=float, default=1.5)
    args = ap.parse_args()

    store = Path(args.store) if args.store else pick_store()
    try:
        store.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        # the remote drive vanished between pick and mkdir — try once more
        print(f"store {store} unavailable ({str(exc)[:60]}); re-picking")
        try:
            store = pick_store()
            store.mkdir(parents=True, exist_ok=True)
        except (OSError, SystemExit) as exc2:
            print(f"no usable store: {exc2}")
            return 0
    print(f"store: {store}")

    rows = json.loads(MANIFEST.read_text(encoding="utf-8"))
    upstream = json.loads(UPSTREAM.read_text(encoding="utf-8"))
    plan = {p["number"]: p for p in json.loads(PLAN.read_text(encoding="utf-8"))}
    ledger: dict = {}
    if LEDGER.is_file():
        try:
            ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            ledger = {}

    tiers = {t.strip().upper() for t in args.tier.split(",")} if args.tier else {"A"}
    only = {int(x) for x in args.only.replace(" ", "").split(",") if x} if args.only else set()

    targets = []
    for r in rows:
        num = r["number"]
        if only:
            if num not in only:
                continue
        else:
            if tiers and "ALL" not in tiers and plan.get(num, {}).get("tier") not in tiers:
                continue
        if r.get("upstream_gone"):
            continue
        targets.append(r)

    tok = token()
    done = skipped = failed = 0
    total_bytes = 0
    for idx, r in enumerate(targets, 1):
        num = r["number"]
        # remote drives (TeraBox/CloudStore) can vanish mid-run: re-pick a store
        if not store.is_dir():
            try:
                store = pick_store()
                store.mkdir(parents=True, exist_ok=True)
                print(f"  store re-picked: {store}", flush=True)
            except (SystemExit, OSError) as exc:
                print(f"  stop: no store available ({exc}) at #{num}")
                break
        path = store / f"{r['slug']}.tar.gz"
        entry = ledger.get(str(num)) or {}
        fresh = False
        if not args.refresh:
            if path.is_file():
                try:
                    fresh = (time.time() - path.stat().st_mtime) < OLD
                except OSError:
                    fresh = False
            if not fresh:
                other = _any_store_file(r["slug"])
                if other is not None:
                    # file lives in another mounted store — record it, skip download
                    ledger[str(num)] = {
                        "number": num, "slug": r["slug"],
                        "bytes": other.stat().st_size,
                        "sha256": entry.get("sha256", ""),
                        "file": other.name, "store": str(other.parent),
                        "fetched_at": entry.get("fetched_at", ""),
                    }
                    skipped += 1
                    continue
        if fresh:
            skipped += 1
            continue
        # keep the drive from filling up
        try:
            free_gb = shutil.disk_usage(str(store)).free / (1024 ** 3)
        except OSError:
            free_gb = 0.0
        if free_gb < args.min_free_gb:
            old_store = str(store)
            try:
                store = pick_store()
            except SystemExit:
                print(f"  stop: no store with {args.min_free_gb} GB free at #{num} "
                      f"(last: {old_store})")
                break
            if str(store) == old_store:
                print(f"  stop: no other store with {args.min_free_gb} GB free at #{num}")
                break
            try:
                free_gb = shutil.disk_usage(str(store)).free / (1024 ** 3)
            except OSError:
                free_gb = 0.0
            if free_gb < args.min_free_gb:
                print(f"  stop: {store} has only {free_gb:.1f} GB free at #{num}")
                break
            print(f"  store switched -> {store} (free {free_gb:.1f} GB)", flush=True)
        branch = upstream.get(str(num), {}).get("default_branch", "")
        status, body, _headers = fetch_tarball(r["owner"], r["repo"], branch, tok)
        if status == 200 and body[:2] == b"\x1f\x8b":
            written = False
            last_err = ""
            for attempt in range(3):
                try:
                    path.write_bytes(body)
                    written = True
                    break
                except OSError as exc:  # remote drives can fail transiently
                    last_err = str(exc)[:120]
                    time.sleep(3 * (attempt + 1))
            if written:
                sha = hashlib.sha256(body).hexdigest()
                ledger[str(num)] = {
                    "number": num, "slug": r["slug"], "bytes": len(body),
                    "sha256": sha, "file": path.name,
                    "store": str(store),
                    "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                }
                done += 1
                total_bytes += len(body)
            else:
                failed += 1
                ledger[str(num)] = {
                    "number": num, "slug": r["slug"], "error": f"write failed: {last_err}",
                    "tried_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                }
        else:
            failed += 1
            ledger[str(num)] = {
                "number": num, "slug": r["slug"], "error": f"http {status}",
                "tried_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            }
            # Back off on rate limiting
            if status in (403, 429):
                print(f"  http {status} at #{num} — back off 45s")
                time.sleep(45)
        if idx % 10 == 0 or idx == len(targets):
            LEDGER.write_text(json.dumps(ledger, indent=1), encoding="utf-8")
            print(f"  {idx}/{len(targets)} ok={done} skip={skipped} fail={failed} "
                  f"MB={total_bytes/1024/1024:.1f} free={free_gb:.1f}", flush=True)

    LEDGER.write_text(json.dumps(ledger, indent=1), encoding="utf-8")
    ok = sum(1 for v in ledger.values() if v.get("file"))
    print(f"tarballs stored: {ok} · {sum(v.get('bytes',0) for v in ledger.values())/1024/1024:.1f} MB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
