#!/usr/bin/env python3
"""OKTIMAS Snapshot — git-less version control.

Usage:
    python tools/snapshot.py save "wave-5 complete"   # create snapshot
    python tools/snapshot.py list                     # show history
    python tools/snapshot.py verify <n>               # integrity check before restore
    python tools/snapshot.py restore <n>              # restore snapshot n (1=latest)

Zips the working tree (excluding junk) into D:\\OKTIMAS_snapshots/.

Hardening (2026-11-28): a snapshot is written to a .part file and published
only after a full ZIP integrity check. Unreadable/locked files are retried and
then recorded in the metadata instead of producing a half-written archive.
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SNAP_DIR = Path(r"D:\OKTIMAS_snapshots")
EXCLUDE_DIRS = {
    "__pycache__", ".oktimas-snapshots", "node_modules", ".venv", "venv",
    "screenshots", "browser_profile", ".git",
    # 2026-11-28: 102,675 cloned sources in repos/ plus large regenerable
    # output/models/cache trees made every snapshot hang. They are re-clonable
    # or regenerable and are not OKTIMAS working state.
    "repos", "external", "output", "models", "generated_images", "pca",
}
EXCLUDE_SUFFIXES = {".pyc", ".tmp", ".sqlite3-wal", ".sqlite3-shm"}
RETRIES = 3
RETRY_DELAY = 0.25
CHUNK = 1024 * 1024


def _iter_files():
    """Yield project files worth snapshotting."""
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        parts = path.relative_to(ROOT).parts
        if any(p in EXCLUDE_DIRS for p in parts):
            continue
        if path.suffix.lower() in EXCLUDE_SUFFIXES:
            continue
        yield path


def _zips() -> list[Path]:
    return sorted(SNAP_DIR.glob("snapshot_*.zip"), reverse=True)


def _write_one(zf: zipfile.ZipFile, path: Path, arc: Path) -> None:
    """Stream one file; open the SOURCE first so a failed read leaves no ZIP entry.

    The 2026-11-28 bug opened the ZIP entry before the source file; OneDrive
    dehydrated files then failed on `path.open()`, leaving an orphan entry and
    thousands of 'Duplicate name' warnings on retry.
    """
    with path.open("rb") as src:
        info = zipfile.ZipInfo.from_file(path, arc.as_posix())
        info.compress_type = zipfile.ZIP_STORED
        with zf.open(info, "w", force_zip64=True) as dest:
            shutil.copyfileobj(src, dest, length=CHUNK)


def save(message: str) -> str:
    """Create a verified, timestamped zip snapshot with a metadata manifest."""
    SNAP_DIR.mkdir(exist_ok=True)
    stamp = time.strftime("%Y%m%d_%H%M%S")
    final = SNAP_DIR / f"snapshot_{stamp}.zip"
    tmp = SNAP_DIR / f".snapshot_{stamp}.zip.part"
    count = 0
    skipped: list[dict[str, str]] = []
    try:
        # ZIP_STORED: no zlib compressor — it was failing mid-write on this
        # OneDrive tree. Speed and reliability beat archive size for a DR zip.
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_STORED, allowZip64=True) as zf:
            for path in _iter_files():
                arc = path.relative_to(ROOT)
                for attempt in range(RETRIES):
                    try:
                        _write_one(zf, path, arc)
                        count += 1
                        break
                    except (OSError, ValueError, RuntimeError) as exc:
                        if attempt == RETRIES - 1:
                            skipped.append({
                                "path": arc.as_posix(),
                                "error": f"{type(exc).__name__}: {exc}",
                            })
                        else:
                            time.sleep(RETRY_DELAY * (attempt + 1))

        # Never publish an unverified archive — this was the 2026-11-28 failure.
        with zipfile.ZipFile(tmp) as zf:
            bad = zf.testzip()
        if bad is not None:
            raise RuntimeError(f"ZIP integrity failed at member: {bad}")
        os.replace(tmp, final)
    finally:
        if tmp.exists():
            tmp.unlink()

    meta = {
        "message": message,
        "files": count,
        "time": stamp,
        "skipped": skipped,
        "verified": True,
        "excluded_dirs": sorted(EXCLUDE_DIRS),
        "excluded_suffixes": sorted(EXCLUDE_SUFFIXES),
    }
    (SNAP_DIR / f"snapshot_{stamp}.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    suffix = f" — skipped {len(skipped)} unreadable" if skipped else ""
    return f"✅ {final.name} — {count} files — '{message}'{suffix}"


def list_snapshots() -> str:
    """List snapshots, newest first. Metadata presence means verified/published."""
    if not SNAP_DIR.exists():
        return "Koi snapshot nahi."
    lines = ["📸 Snapshots (newest first):"]
    for i, zp in enumerate(_zips(), 1):
        meta = SNAP_DIR / (zp.stem + ".json")
        msg = "? (no verified metadata — DO NOT RESTORE)"
        if meta.exists():
            try:
                data = json.loads(meta.read_text(encoding="utf-8"))
                msg = data.get("message", "?")
                if not data.get("verified", False):
                    msg += " [unverified]"
            except Exception:
                pass
        lines.append(f"  {i}. {zp.name} — {msg}")
    return "\n".join(lines)


def verify(n: int) -> str:
    """Check archive integrity without extracting anything."""
    zips = _zips()
    if not 1 <= n <= len(zips):
        return f"❌ Snapshot {n} nahi hai (1..{len(zips)})."
    zp = zips[n - 1]
    meta = SNAP_DIR / (zp.stem + ".json")
    if not meta.exists():
        return f"❌ {zp.name}: metadata nahi — restore ke liye invalid."
    with zipfile.ZipFile(zp) as zf:
        bad = zf.testzip()
        members = len(zf.namelist())
    if bad is not None:
        return f"❌ {zp.name}: corrupt member {bad}."
    return f"✅ {zp.name}: {members} members, ZIP integrity OK, metadata present."


def restore(n: int) -> str:
    """Restore verified snapshot n (1 = latest) over the working tree."""
    zips = _zips()
    if not 1 <= n <= len(zips):
        return f"❌ Snapshot {n} nahi hai (1..{len(zips)})."
    zp = zips[n - 1]
    meta = SNAP_DIR / (zp.stem + ".json")
    if not meta.exists():
        return f"❌ {zp.name}: metadata nahi — incomplete snapshot, restore block."
    with zipfile.ZipFile(zp) as zf:
        bad = zf.testzip()
        if bad is not None:
            return f"❌ {zp.name}: corrupt member {bad} — restore block."
        zf.extractall(ROOT)
    return f"✅ Restored {zp.name}"


def main() -> int:
    """CLI entry."""
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 1
    cmd = args[0].casefold()
    if cmd == "save":
        print(save(" ".join(args[1:]) or "no message"))
    elif cmd == "list":
        print(list_snapshots())
    elif cmd == "verify":
        print(verify(int(args[1])))
    elif cmd == "restore":
        print(restore(int(args[1])))
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
