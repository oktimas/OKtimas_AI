#!/usr/bin/env python3
"""Conservative workspace cleanup — quarantine debris, never delete.

The repo root and docs/ accumulated run logs, .erc/.out/.err files, temp JSON
dumps and one-off analysis files from earlier sessions.  This script moves only
clearly non-source debris into `_archive/cleanup_2026-12-18/`, writing a
manifest with the original path, size and SHA-256 so every file can be restored
or deleted by the user with full information.  Source, config, data used by the
app, tests and `.env` are never touched.

    python scripts/cleanup_workspace_2026_12_18.py --dry-run
    python scripts/cleanup_workspace_2026_12_18.py
"""
from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import shutil
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "_archive" / "cleanup_2026-12-18"

ROOT_PATTERNS = [
    "_runner*.log", "_runner*.err", "_runner*.out",
    "_audit*.out", "audit_out.txt", "mx_reg.txt", "reg_check.txt",
    "speech_engine_debug.log", "skidl_REPL.log", "skidl_REPL.erc",
    "test_repo690_cad_batch4.log", "test_repo690_cad_batch4.erc",
    "suite_details.log", "suite_details.erc", "run_tests.erc",
    "_final_verify_complete2.err", "_missing_ops.txt", "_missing_ops_raw.txt",
    "_a14.json", "_a14b.json", "_it.txt", "_ip.txt", "null",
    ".tmp_*.py", "_tmp_*.py", "_tmp_*.txt", "_tmp_*.out",
]
DOCS_PATTERNS = ["*.log", "*.out", "*.err", "*.erc"]

PROTECTED = {".env", "_suite_failures.json", "requirements.txt",
             "requirements.lock.txt", "pyproject.toml"}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def candidates() -> list[Path]:
    out: list[Path] = []
    for path in ROOT.iterdir():
        if path.is_file() and path.name not in PROTECTED:
            if any(fnmatch.fnmatch(path.name, pat) for pat in ROOT_PATTERNS):
                out.append(path)
    docs = ROOT / "docs"
    if docs.is_dir():
        for path in docs.iterdir():
            if path.is_file() and any(fnmatch.fnmatch(path.name, pat)
                                      for pat in DOCS_PATTERNS):
                out.append(path)
    return sorted(set(out))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    files = candidates()
    total = sum(p.stat().st_size for p in files)
    print("candidates: %d files, %.1f MB" % (len(files), total / 1e6))
    for path in files[:12]:
        print("  ", path.relative_to(ROOT))
    if args.dry_run:
        print("dry-run: nothing moved")
        return 0
    DEST.mkdir(parents=True, exist_ok=True)
    manifest = {"created_at": datetime.now().isoformat(timespec="seconds"),
                "reason": "root/docs run debris; reversible quarantine",
                "files": []}
    moved = 0
    for path in files:
        rel = path.relative_to(ROOT)
        target = DEST / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            digest = sha256(path)
            size = path.stat().st_size
            shutil.move(str(path), str(target))
            manifest["files"].append({"path": str(rel), "bytes": size,
                                      "sha256": digest,
                                      "restored_path": str(target)})
            moved += 1
        except Exception as exc:  # noqa: BLE001 - report, keep going
            print("  skip", rel, exc)
    (DEST / "MANIFEST.json").write_text(
        json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    print("moved %d files to %s (%.1f MB)"
          % (moved, DEST.relative_to(ROOT), total / 1e6))
    print("restore: move files back using MANIFEST.json (sha256 included)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
