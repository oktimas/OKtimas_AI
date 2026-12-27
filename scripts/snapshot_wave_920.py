#!/usr/bin/env python3
"""Fetch list-#920 upstream sources over HTTPS when `git clone` is unreachable.

The git protocol to GitHub is timing out on this machine (300 s per attempt), but
plain HTTPS works.  So this script fetches the repository's own source archive
(`codeload.github.com/<owner>/<repo>/tar.gz/refs/heads/<branch>`) and unpacks it —
the upstream source tree, not a git history.  What it is and is not:

  * it IS the upstream source, exactly as published for that branch
  * it is NOT a git clone: there is no `.git`, no commit history
  * the provenance is recorded in `<dir>/.oktimas_source_snapshot.json`
    (url, branch, bytes, fetched_at) — never presented as a commit pin

Safety: size cap per repo, free-space floor, tar extracted with
`filter="data"` (no path traversal, no device files), nothing overwritten that
carries an OKTIMAS marker.

    python scripts/snapshot_wave_920.py --dry-run
    python scripts/snapshot_wave_920.py --workers 3 --cap-mb 150
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tarfile
import tempfile
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
WAVE = ROOT / "repo_sync" / "targets" / "new_920.txt"
STATE = ROOT / "repo_sync" / "state" / "snapshot_920.json"
SPECS = ROOT / "brain" / "data" / "empire_specs.json"
MARKER = ".oktimas_source_snapshot.json"
GIT_MARKER = ".oktimas_clone_ok"
DEFAULT_DEST = Path(r"F:\OKTIMAS_REPOS")
UA = "Mozilla/5.0 (compatible; OKTIMAS-snapshot/1.0)"
BRANCHES = ("main", "master")
_lock = threading.Lock()


def load_state(state_file: Path = STATE) -> dict:
    if state_file.exists():
        try:
            return json.loads(state_file.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            pass
    return {"updated": None, "dest": str(DEFAULT_DEST), "repos": {}}


def save_state(state: dict, state_file: Path = STATE) -> None:
    with _lock:
        state["updated"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        state_file.parent.mkdir(parents=True, exist_ok=True)
        tmp = state_file.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(state, indent=1, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, state_file)


def parse_wave(path: Path) -> list[dict]:
    rows = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        while len(parts) < 4:
            parts.append("")
        owner, _, repo = parts[1].partition("/")
        rows.append({"n": parts[0], "slug": parts[1], "owner": owner,
                     "repo": repo, "url": parts[2], "note": parts[3]})
    return rows


def free_gb(path: Path) -> float:
    try:
        return shutil.disk_usage(str(path)).free / 1_000_000_000
    except OSError:
        return 0.0


def wait_for_drive(dest_root: Path, timeout_s: float = 300.0, poll: float = 5.0) -> bool:
    """Wait until the destination volume is mounted again.

    The 1 TB TeraBox drive (T:) detaches and reattaches every few minutes; without
    this wait a worker sees `free_gb == 0` and exits as if the disk were full.
    """
    deadline = time.time() + max(0.0, timeout_s)
    while True:
        try:
            if shutil.disk_usage(str(dest_root)).free > 0:
                return True
        except OSError:
            pass
        if time.time() >= deadline:
            return False
        time.sleep(poll)


def canonical_slug_map() -> dict[str, str]:
    try:
        manifest = json.loads(SPECS.read_text(encoding="utf-8"))
    except Exception:
        return {}
    return {str(r.get("slug", "")).lower(): str(r.get("canonical_slug") or r.get("slug"))
            for r in manifest if isinstance(r, dict)}


def download(url: str, cap: int, timeout: int = 180) -> tuple[bool, bytes, str]:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            buf = bytearray()
            while True:
                chunk = resp.read(1 << 20)
                if not chunk:
                    break
                buf.extend(chunk)
                if len(buf) > cap:
                    return False, b"", f"over cap ({len(buf)} bytes)"
            return True, bytes(buf), ""
    except urllib.error.HTTPError as exc:
        return False, b"", f"http {exc.code}"
    except Exception as exc:  # noqa: BLE001
        return False, b"", str(exc)[:160]


def snapshot_one(row: dict, dest_root: Path, slugs: dict[str, str],
                 cap_mb: int, branch_hint: str = "") -> dict:
    target = dest_root / f"{row['owner']}__{row['repo']}"
    out = {"n": row["n"], "slug": row["slug"], "path": str(target)}
    if (target / GIT_MARKER).exists():
        out.update({"status": "git-clone-present"})
        return out
    if (target / MARKER).exists():
        out.update({"status": "present"})
        return out
    upstream = slugs.get(row["slug"].lower()) or row["slug"]
    if "/" not in upstream or upstream.split("/")[0] in ("petsc", "slepc", "scotch", "nektar",
                                                        "gpaw", "libxc", "Remmina"):
        out.update({"status": "skipped", "note": f"not a GitHub project ({upstream})"})
        return out

    branches = (branch_hint,) if branch_hint else BRANCHES
    cap = cap_mb * 1_000_000
    for branch in branches:
        url = f"https://codeload.github.com/{upstream}/tar.gz/refs/heads/{branch}"
        ok, blob, note = download(url, cap)
        if not ok:
            if note.startswith("http 404"):
                continue
            out.update({"status": "failed", "note": note, "url": url})
            return out
        tmpdir = Path(tempfile.mkdtemp(prefix="oktimas_snap_"))
        try:
            archive = tmpdir / "src.tar.gz"
            archive.write_bytes(blob)
            extract = tmpdir / "x"
            extract.mkdir()
            with tarfile.open(archive, "r:gz") as tar:
                try:
                    tar.extractall(extract, filter="data")
                except TypeError:  # older Python without the filter argument
                    tar.extractall(extract)
            children = [p for p in extract.iterdir()]
            root = children[0] if len(children) == 1 and children[0].is_dir() else extract
            if target.exists():
                shutil.rmtree(target, ignore_errors=True)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(root), str(target))
            meta = {"slug": row["slug"], "upstream": upstream, "url": url,
                    "branch": branch, "bytes": len(blob),
                    "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "kind": "https-tarball-snapshot",
                    "note": "source tree only; not a git clone (git protocol unreachable)"}
            (target / MARKER).write_text(json.dumps(meta, indent=1), encoding="utf-8")
            out.update({"status": "snapshot", "branch": branch,
                        "size_mb": round(len(blob) / 1_000_000, 2), "url": url})
            return out
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)
    out.update({"status": "missing", "note": "404 on main and master"})
    return out


def license_from_tar(blob: bytes) -> tuple[str, str, str]:
    """Read LICENSE/COPYING straight from the tarball bytes (no extraction).

    Returns (license_file, spdx, detail).  This lets the manifest's licence truth
    be upgraded without writing thousands of small files to a flaky drive.
    """
    import io
    try:
        from scripts.apply_clone_licenses_920 import classify
    except Exception:  # noqa: BLE001
        return "", "", ""
    try:
        with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as tar:
            names = tar.getnames()
            hits = [n for n in names if n.split("/")[-1].upper().startswith(
                ("LICENSE", "COPYING", "LICENCE", "UNLICENSE"))]
            for name in hits[:3]:
                try:
                    member = tar.getmember(name)
                    if member.size > 200_000:
                        continue
                    text = tar.extractfile(member).read().decode("utf-8", "replace")
                except Exception:  # noqa: BLE001
                    continue
                spdx, reason = classify(text)
                return name.split("/")[-1], spdx, reason
    except Exception:  # noqa: BLE001
        return "", "", ""
    return "", "", ""


def snapshot_one_archive(row: dict, dest_root: Path, slugs: dict[str, str],
                         cap_mb: int) -> dict:
    """Download the source tarball and keep it as ONE file (no extraction).

    The 15 GB drives on this machine throw WinError 1117 when extracting a repo
    into hundreds of small files; writing one .tar.gz per repo is reliable and
    still gives us the complete upstream source + licence.
    """
    name = f"{row['owner']}__{row['repo']}"
    arch_dir = dest_root / "_archives"
    archive = arch_dir / f"{name}.tar.gz"
    sidecar = arch_dir / f"{name}.json"
    out = {"n": row["n"], "slug": row["slug"], "path": str(archive)}
    if archive.exists() and sidecar.exists():
        out.update({"status": "present"})
        return out
    target = dest_root / name
    if (target / MARKER).exists() or (target / GIT_MARKER).exists():
        out.update({"status": "present", "note": "extracted tree already on disk",
                    "path": str(target)})
        return out
    upstream = slugs.get(row["slug"].lower()) or row["slug"]
    if "/" not in upstream:
        out.update({"status": "skipped", "note": f"not a GitHub project ({upstream})"})
        return out
    cap = cap_mb * 1_000_000
    for branch in BRANCHES:
        url = f"https://codeload.github.com/{upstream}/tar.gz/refs/heads/{branch}"
        ok, blob, note = download(url, cap)
        if not ok:
            if note.startswith("http 404"):
                continue
            out.update({"status": "failed", "note": note, "url": url})
            return out
        lic_file, spdx, detail = license_from_tar(blob)
        meta = {"slug": row["slug"], "upstream": upstream, "url": url,
                "branch": branch, "bytes": len(blob),
                "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "kind": "https-tarball-archive",
                "license_file": lic_file, "license": spdx or "unverified",
                "license_detail": detail,
                "note": "single-file source archive; extract with tar -xzf when needed"}
        last_err = ""
        for attempt in range(1, 7):
            try:
                arch_dir.mkdir(parents=True, exist_ok=True)
                # Cloud drives (TeraBox/rclone) do not reliably support
                # write-tmp-then-rename; write the final file directly and retry.
                archive.write_bytes(blob)
                sidecar.write_text(json.dumps(meta, indent=1), encoding="utf-8")
                last_err = ""
                break
            except OSError as exc:
                last_err = str(exc)
                # the drive may have detached mid-write: wait for it to come back
                wait_for_drive(dest_root, 120.0)
                time.sleep(1.0 * attempt)
        if last_err:
            out.update({"status": "failed", "note": f"disk write: {last_err}"[:160]})
            return out
        out.update({"status": "snapshot", "branch": branch,
                    "size_mb": round(len(blob) / 1_000_000, 2), "url": url,
                    "license": spdx or "unverified", "license_file": lic_file})
        return out
    out.update({"status": "missing", "note": "404 on main and master"})
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--wave", default=str(WAVE))
    ap.add_argument("--dest", default=str(DEFAULT_DEST))
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--cap-mb", type=int, default=150)
    ap.add_argument("--floor-gb", type=float, default=3.0)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--state", default="", help="per-stream state file (parallel runs)")
    ap.add_argument("--archive", action="store_true",
                    help="keep one .tar.gz per repo instead of extracting (flaky drives)")
    ap.add_argument("--wait-drive", type=float, default=0.0,
                    help="seconds to wait for the destination drive to remount (cloud drives flap)")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    wave = Path(args.wave)
    if not wave.is_absolute():
        wave = ROOT / wave
    dest_root = Path(args.dest)
    if args.wait_drive:
        wait_for_drive(dest_root, args.wait_drive)
    dest_root.mkdir(parents=True, exist_ok=True)
    state_file = Path(args.state) if args.state else STATE
    if not state_file.is_absolute():
        state_file = ROOT / state_file
    rows = parse_wave(wave)
    slugs = canonical_slug_map()
    state = load_state(state_file)
    repos = state.setdefault("repos", {})

    todo = []
    for row in rows:
        target = dest_root / f"{row['owner']}__{row['repo']}"
        if (target / MARKER).exists() or (target / GIT_MARKER).exists():
            continue
        if args.archive:
            arch = dest_root / "_archives" / f"{row['owner']}__{row['repo']}.tar.gz"
            side = arch.with_suffix(".json")
            if arch.exists() and side.exists():
                continue
        if args.limit and len(todo) >= args.limit:
            break
        todo.append(row)

    print(f"wave rows: {len(rows)} | to snapshot: {len(todo)}")
    if args.dry_run:
        for row in todo[:10]:
            print("  PLAN", row["n"], row["slug"], "->",
                  slugs.get(row["slug"].lower(), row["slug"]))
        return 0

    done = 0
    counts: dict[str, int] = {}
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = {}
        for row in todo:
            free = free_gb(dest_root)
            if free < args.floor_gb:
                if args.wait_drive and wait_for_drive(dest_root, args.wait_drive):
                    free = free_gb(dest_root)
                if free < args.floor_gb:
                    print(f"[space] free {free:.2f} GB below floor — stopping cleanly")
                    break
            fn = snapshot_one_archive if args.archive else snapshot_one
            futures[pool.submit(fn, row, dest_root, slugs, args.cap_mb)] = row
        for fut in as_completed(futures):
            row = futures[fut]
            try:
                result = fut.result()
            except Exception as exc:  # noqa: BLE001
                result = {"slug": row["slug"], "status": "failed", "note": repr(exc)}
            repos[result.get("slug") or row["slug"]] = result
            counts[result["status"]] = counts.get(result["status"], 0) + 1
            done += 1
            print(f"[{done}/{len(futures)}] {result['status']:<9} {row['slug']:<45} "
                  f"{result.get('size_mb', '')} {result.get('note', '')}", flush=True)
            save_state(state, state_file)

    print("summary:", counts)
    print("state:", state_file)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
