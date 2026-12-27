#!/usr/bin/env python
"""Back up the whole repo911 deliverable onto the 1 TB drive (T:).

What goes in the archive:
    docs/repo911/**/*.md,*.json   (MANIFEST, STATE, REPORT, LICENSES, CAPABILITIES,
                                   TARBALLS, CLONEMAP, INDEX, WAVE reports, README)
    brain/repo911_core.py, brain/repo911_gateway.py
    brain/repo911_<n>_<name>.py   (911 declarations)
    scripts/repo911_*.py
    tests/test_repo911_*.py
    scripts/tool_registry_audit.py, scripts/tool_safety_audit.py, scripts/todo_truth.py
    docs/TOOL_DISCOVERY.md, docs/TOOL_SAFETY_AUDIT.md, docs/TOOL_REGISTRY_AUDIT.md,
    docs/OKTIMAS_HYGIENE_AUDIT.md, docs/HYGIENE_ACTIONS.md

NOT included: docs/repo911/readmes (third-party corpus, refetchable, gitignored).

Writes <T>:/OKTIMAS_BACKUPS/repo911_<UTC date>.zip + a .sha256 sidecar.
Retries if the remote drive flickers (same reason the tarball store does).

Usage: python scripts/repo911_backup.py [--out T:/OKTIMAS_BACKUPS]
"""
from __future__ import annotations

import argparse
import hashlib
import shutil
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_PARTS = {"readmes", "__pycache__", ".git", "node_modules"}


def big_volume(min_gb: float = 500.0) -> Path | None:
    for letter in "TUVWXYZQRSTPONMLKJIHGFED":
        root = Path(f"{letter}:/")
        try:
            if not root.is_dir():
                continue
            usage = shutil.disk_usage(str(root))
        except OSError:
            continue
        if usage.total / (1024 ** 3) >= min_gb and usage.free > 2 * 1024 ** 3:
            return root
    return None


def collect() -> list[Path]:
    files: list[Path] = []
    for pattern in (
        "docs/repo911/**/*.md", "docs/repo911/**/*.json",
        "docs/TOOL_DISCOVERY.md", "docs/TOOL_SAFETY_AUDIT.md",
        "docs/TOOL_SAFETY_AUDIT.json", "docs/TOOL_REGISTRY_AUDIT.md",
        "docs/TOOL_REGISTRY_AUDIT.json", "docs/OKTIMAS_HYGIENE_AUDIT.md",
        "docs/OKTIMAS_HYGIENE_AUDIT.json", "docs/HYGIENE_ACTIONS.md",
        "docs/TODO_TRUTH.json",
        "brain/repo911_core.py", "brain/repo911_gateway.py",
        "brain/repo911_*.py",
        "scripts/repo911_*.py", "scripts/tool_registry_audit.py",
        "scripts/tool_safety_audit.py", "scripts/todo_truth.py",
        "tests/test_repo911_*.py", "tests/test_tool_index.py",
    ):
        for p in ROOT.glob(pattern):
            if p.is_file() and not (SKIP_PARTS & set(p.parts)):
                files.append(p)
    return sorted(set(files))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    vol = Path(args.out) if args.out else None
    if vol is None:
        v = big_volume()
        if v is None:
            print("1 TB volume not mounted — cannot back up")
            return 1
        vol = v / "OKTIMAS_BACKUPS"

    files = collect()
    stamp = time.strftime("%Y%m%d_%H%M%S")
    name = f"repo911_backup_{stamp}.zip"
    tmp = ROOT / f"_{name}.tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for p in files:
            zf.write(p, str(p.relative_to(ROOT)).replace("\\", "/"))
    size = tmp.stat().st_size
    digest = hashlib.sha256(tmp.read_bytes()).hexdigest()

    # Remote drives (TeraBox T:) vanish and come back: retry the copy itself.
    dest = None
    for attempt in range(1, 9):
        try:
            vol.mkdir(parents=True, exist_ok=True)
            dest = vol / name
            shutil.copy2(tmp, dest)
            if dest.is_file() and dest.stat().st_size == size:
                break
            dest = None
        except OSError as exc:
            print(f"attempt {attempt}: 1 TB not ready ({str(exc)[:60]}) — retry in 15s")
            dest = None
        time.sleep(15)
    if dest is None:
        print(f"backup failed: 1 TB volume unavailable; zip kept at {tmp}")
        return 1
    try:
        tmp.unlink()
    except OSError:
        pass
    try:
        (vol / f"{name}.sha256").write_text(f"{digest}  {name}\n", encoding="utf-8")
    except OSError:
        pass
    print(f"backup: {dest}  ({size/1024/1024:.1f} MB, {len(files)} files)")
    print(f"sha256: {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
