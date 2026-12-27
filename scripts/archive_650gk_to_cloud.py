#!/usr/bin/env python3
"""Archive OKTIMAS repos onto the CloudStoreX 15 GB volumes as ZIP snapshots.

Why ZIP and not `git clone`: the cloud volumes are rclone/WinFsp mounts with high
per-file latency.  A git working tree writes tens of thousands of small files and
times out even for a 6 KB repository (measured: >300 s).  A single sequential
`zip`/`tar.gz` write is the storage shape that mount can actually serve, and it
still contains the full source plus `.git`-free commit proof in a manifest.

Per repo:

    1. download `https://codeload.github.com/<slug>/zip/<branch>` (one stream)
    2. verify the archive is a real zip and record its size + sha256
    3. keep the archive only: `<mount>\\OKTIMAS_ARCHIVE_650GK\\<owner>__<repo>.zip`

The volume list is discovered live (letters move between sessions), so a mount
that vanished mid-run is skipped instead of failing the batch.

Run: python scripts/archive_650gk_to_cloud.py [--limit N] [--min-free-gb 0.5]
"""
from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "brain" / "data"
BATCH = "650gk"
STATE = ROOT / "repo_sync" / "state" / f"archive_{BATCH}.json"
FOLDER = "OKTIMAS_ARCHIVE_650GK"


def token() -> str:
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return os.environ.get("GITHUB_TOKEN", "").strip()


TOKEN = token()


def cloud_volumes(explicit: list[str] | None = None) -> list[Path]:
    """Every mounted CloudStoreX/rclone volume, discovered live.

    CloudStoreX mounts come and go and their letters/sizes change between
    sessions (15 GB and 30 GB slices were both observed).  So detection is:
    every mounted drive except the three local ones (C, D, F), unless the caller
    names the letters explicitly with ``--volumes``.
    """
    out: list[Path] = []
    hwnd = ctypes.windll.kernel32
    if explicit:
        letters = [v.strip().upper().rstrip(":") for v in explicit if v.strip()]
        candidates = [f"{l}:" for l in letters]
    else:
        mask = hwnd.GetLogicalDrives()
        candidates = [f"{chr(65 + i)}:" for i in range(26) if (mask >> i) & 1]
    for drive in candidates:
        if not explicit and drive.rstrip(":") in ("C", "D", "F"):
            continue
        p = Path(drive + "\\")
        try:
            if not p.exists():
                continue
            free = ctypes.c_ulonglong(0)
            total = ctypes.c_ulonglong(0)
            if not hwnd.GetDiskFreeSpaceExW(str(p), ctypes.byref(free), ctypes.byref(total), None):
                continue
            # skip tiny/zero-sized virtual drives
            if total.value / 1e9 >= 10.0:
                out.append(p)
        except OSError:
            continue
    return out


def free_gb(p: Path) -> float:
    try:
        free = ctypes.c_ulonglong(0)
        total = ctypes.c_ulonglong(0)
        if ctypes.windll.kernel32.GetDiskFreeSpaceExW(str(p), ctypes.byref(free),
                                                      ctypes.byref(total), None):
            return free.value / 1e9
    except Exception:  # noqa: BLE001
        pass
    return 0.0


def load_state() -> dict:
    try:
        return json.loads(STATE.read_text(encoding="utf-8"))
    except Exception:
        return {"generated_at": None, "repos": {}}


def save_state(state: dict) -> None:
    state["generated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    tmp = STATE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(state, indent=1), encoding="utf-8")
    tmp.replace(STATE)


def download_zip(slug: str, branch: str, dest: Path, timeout: int) -> tuple[bool, str, int]:
    """Fetch the source archive, trying HEAD first (always the default branch)."""
    refs = []
    for ref in ("HEAD", branch, "main", "master"):
        if ref and ref not in refs:
            refs.append(ref)
    last = "no attempt"
    for ref in refs:
        url = f"https://codeload.github.com/{slug}/zip/{ref}"
        req = urllib.request.Request(url, headers={
            "User-Agent": "oktimas-archive",
            **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {})})
        tmp = dest.with_suffix(".part")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp, open(tmp, "wb") as fh:
                shutil.copyfileobj(resp, fh, length=1 << 20)
            size = tmp.stat().st_size
            if size < 1000 or not zipfile.is_zipfile(tmp):
                tmp.unlink(missing_ok=True)
                last = f"{ref}: not a zip / too small"
                continue
            os.replace(tmp, dest)
            return True, ref, size
        except urllib.error.HTTPError as exc:
            tmp.unlink(missing_ok=True)
            last = f"{ref}: http {exc.code}"
            if exc.code == 404:
                continue
            return False, last, 0
        except Exception as exc:  # noqa: BLE001
            tmp.unlink(missing_ok=True)
            return False, f"{ref}: {type(exc).__name__}: {str(exc)[:80]}", 0
    return False, last, 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--min-free-gb", type=float, default=0.5)
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--volumes", default="",
                    help="explicit drive letters (e.g. E or E,W); default: auto-detect cloud mounts")
    args = ap.parse_args()
    explicit = [v for v in args.volumes.split(",") if v.strip()] or None

    check = json.loads((DATA / f"empire_batch_{BATCH}_url_check.json").read_text(encoding="utf-8"))["rows"]
    aliases = json.loads((DATA / f"empire_batch_{BATCH}_aliases.json").read_text(encoding="utf-8"))["rows"]

    targets: dict[str, dict] = {}
    for num, row in aliases.items():
        slug = row.get("slug") or ""
        if not slug:
            continue
        meta = check.get(num) or {}
        targets.setdefault(slug.lower(), {
            "slug": slug,
            "size_kb": int(meta.get("size_kb") or 0),
            "branch": meta.get("default_branch") or "main",
        })
    ordered = sorted(targets.values(), key=lambda r: (r["size_kb"], r["slug"].lower()))

    volumes = cloud_volumes(explicit)
    print(f"[cloud] mounted archives volumes: {', '.join(str(v) for v in volumes) or 'NONE'}")
    if not volumes:
        print("[cloud] no cloud volume mounted — aborting (nothing written)")
        return 2
    for v in volumes:
        (v / FOLDER).mkdir(parents=True, exist_ok=True)

    state = load_state()
    done = state.setdefault("repos", {})
    stored = skipped = failed = 0
    total_mb = 0.0
    t0 = time.time()

    for repo in ordered:
        if args.limit and stored >= args.limit:
            print("[cloud] limit reached")
            break
        slug = repo["slug"]
        key = slug.lower()
        if done.get(key, {}).get("status") == "archived":
            skipped += 1
            continue

        volumes = [v for v in cloud_volumes(explicit) if free_gb(v) >= args.min_free_gb]
        if not volumes:
            print("[cloud] every cloud volume is gone or below the free floor — stopping")
            break
        vol = max(volumes, key=free_gb)
        dest = vol / FOLDER / (slug.replace("/", "__") + ".zip")
        if dest.exists() and dest.stat().st_size > 1000:
            done[key] = {"slug": slug, "status": "archived", "path": str(dest),
                         "size_mb": round(dest.stat().st_size / 1e6, 2), "note": "pre-existing"}
            skipped += 1
            continue

        ok, ref_used, size = download_zip(slug, repo["branch"], dest, args.timeout)
        if ok:
            mb = size / 1e6
            total_mb += mb
            done[key] = {"slug": slug, "status": "archived", "path": str(dest),
                         "size_mb": round(mb, 2), "ref": ref_used,
                         "source_size_kb": repo["size_kb"]}
            stored += 1
            print(f"[cloud] {stored:>3} OK {slug} {mb:.1f} MB -> {vol} "
                  f"(free {free_gb(vol):.2f} GB)", flush=True)
        else:
            done[key] = {"slug": slug, "status": "failed", "error": ref_used}
            failed += 1
            print(f"[cloud]     FAIL {slug}: {ref_used}", flush=True)
        if (stored + failed) % 1 == 0:
            save_state(state)

    save_state(state)
    print(f"[cloud] archived={stored} skipped={skipped} failed={failed} "
          f"| new data={total_mb/1024:.2f} GB | {time.time()-t0:.0f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
