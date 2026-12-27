"""Restore files quarantined by roadmap/dead_code_quarantine.py.

Dry-run by default. Pass --confirm after checking the printed plan.
Every file is sha256-verified before it is moved back. Nothing is deleted.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_MANIFEST = os.path.join(ROOT, "docs", "DEAD_CODE_QUARANTINE_MANIFEST.json")


def sha256(path):
    """Return the hex sha256 of a file without loading it all into memory."""
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_path(root, rel):
    """Resolve rel inside root, or return None when it escapes root."""
    root = os.path.abspath(root)
    candidate = os.path.abspath(os.path.join(root, rel))
    try:
        if os.path.commonpath([root, candidate]) != root:
            return None
    except ValueError:
        return None
    return candidate


def main(argv=None):
    """Plan or perform verified restores from _quarantine/."""
    parser = argparse.ArgumentParser(description="Restore quarantined dead-code modules.")
    parser.add_argument("--manifest", default=DEFAULT_MANIFEST)
    parser.add_argument("--base", default=None)
    parser.add_argument("--confirm", action="store_true")
    args = parser.parse_args(argv)

    with open(args.manifest, encoding="utf-8") as fh:
        manifest = json.load(fh)
    base = os.path.abspath(args.base or manifest.get("base") or ROOT)
    quarantine = os.path.join(base, "_quarantine")
    candidates = manifest.get("candidates", [])
    if not isinstance(candidates, list):
        candidates = []

    moved, failed = [], []
    for item in sorted(candidates, key=lambda c: str(c.get("path", ""))):
        if not isinstance(item, dict):
            continue
        rel = str(item.get("path", ""))
        record = {"module": str(item.get("module", "")), "path": rel}
        src = safe_path(quarantine, rel)
        dst = safe_path(base, rel)
        if src is None or dst is None:
            failed.append({**record, "reason": "unsafe_path"})
            continue
        if not os.path.isfile(src):
            failed.append({**record, "reason": "missing_quarantined_file"})
            continue
        if os.path.exists(dst):
            # Never overwrite an existing file.
            failed.append({**record, "reason": "destination_exists"})
            continue
        if sha256(src) != str(item.get("sha256", "")):
            # Do not restore a file that changed while quarantined.
            failed.append({**record, "reason": "sha256_mismatch"})
            continue
        if not args.confirm:
            moved.append({**record, "action": "planned"})
            continue
        try:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            try:
                os.rename(src, dst)
            except OSError:
                shutil.move(src, dst)
            moved.append({**record, "action": "restored"})
        except Exception as exc:
            failed.append({**record, "reason": "restore_error(%s)" % type(exc).__name__})

    result = {
        "ok": True,
        "dry_run": not args.confirm,
        "moved": moved,
        "failed": failed,
    }
    print("mode=%s moved=%d failed=%d" % (
        "dry-run" if result["dry_run"] else "confirm", len(moved), len(failed)))
    return result


if __name__ == "__main__":
    raise SystemExit(0 if main().get("ok") else 1)
