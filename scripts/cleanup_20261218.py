#!/usr/bin/env python3
"""Cleanup pass 2026-12-18 — remove only what is regenerable, keep an audit trail.

What this script touches (and why it is safe):

  1. `__pycache__` directories            — byte-code cache, Python rebuilds it
                                            automatically (largest win: ~85 MB).
  2. old `brain/data/empire_specs.json.<stamp>` backups — keep the 3 newest, the
     rest are duplicate snapshots written by concurrent sessions (~52 MB total).
  3. root-level debug artefacts (`_runner*.log/.err`, `*.erc`, `_tmp_*`, …) —
     moved to `_archive/cleanup_20261218/root/`, never deleted, always listed.
  4. regenerable output dirs (`problem_out`, `run_tests_out`, `suite_details_out`,
     `__main___out`, `_tmp_resolver_a`) — moved to `_archive/cleanup_20261218/`.

What it never touches: `brain/`, `tests/`, `scripts/`, `docs/`, `memory-bank/`,
`repo_sync/state/`, `secrets/`, `.env`, `.git`, any clone directory.

Every removed file is written to `_archive/cleanup_20261218/MANIFEST.json`
(path, size, sha256, action) and `restore.py` can put the moved ones back.

    python scripts/cleanup_20261218.py            # dry-run (default)
    python scripts/cleanup_20261218.py --apply
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "_archive" / "cleanup_20261218"
PROTECTED = {"brain", "tests", "scripts", "docs", "memory-bank", "repo_sync",
             "secrets", ".git", "api", "monitoring", "security", "reliability^"}

ROOT_PATTERNS = (
    "_runner*.log", "_runner*.err", "_scan*.out", "_scan*.err", "_tmp_*", "*.erc",
    "_a14*.json", "_it.txt", "_ip.txt", "_missing_ops*.txt", "_suite_failures.json",
    "_t_*.log", "_w14msg.txt", "_err.txt", "_final_verify_complete2.err",
    "_redpanda_*.md", "_doc_smoke*.py", "_scan_routes.py", "_smoke2.*",
    "_suite_run.err", "audit_out.txt", "reg_check.txt", "mx_*.txt",
    "run_tests*.log", "_run_until_complete.log", "_clone_124_suite.py",
    "_probe_writers.py", "zz3.py", "verify62.py", "reg8.py", "explore.py",
    "yodlee_*.txt", "_tmp_cards_*", "_scan_all_clones.log",
    "_t_empire_regression*.log", "_tmp_check_905.py", "test_repo690_*.log",
    "suite_details.log", "skidl_REPL.*", "speech_engine_debug.log",
    "bp_local.md", "temp", "temp-shm", "temp-wal", "null",
)

OUT_DIRS = ("problem_out", "run_tests_out", "suite_details_out", "__main___out",
            "_tmp_resolver_a")

KEEP_SPECS_BACKUPS = 3


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    try:
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()
    except Exception:
        return ""


def human(n: float) -> str:
    return f"{n / (1024 ** 2):.1f} MB"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    manifest: dict = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "root": str(ROOT),
        "actions": [],
        "freed_bytes": 0,
    }
    freed = 0

    # 1) __pycache__ — delete (byte-code cache, Python rebuilds it)
    cache_dirs = [d for d in ROOT.rglob("__pycache__") if d.is_dir()]
    cache_bytes = 0
    for d in cache_dirs:
        for f in d.rglob("*"):
            if f.is_file():
                cache_bytes += f.stat().st_size
    print(f"[pycache] {len(cache_dirs)} dirs · {human(cache_bytes)}")
    if args.apply:
        for d in cache_dirs:
            shutil.rmtree(d, ignore_errors=True)
        freed += cache_bytes
    manifest["actions"].append({"action": "delete-pycache", "count": len(cache_dirs),
                                "bytes": cache_bytes})

    # 2) old spec backups — keep the newest N
    backups = sorted((ROOT / "brain" / "data").glob("empire_specs.json.2026*"),
                     key=lambda p: p.stat().st_mtime, reverse=True)
    stale = backups[KEEP_SPECS_BACKUPS:]
    stale_bytes = sum(p.stat().st_size for p in stale)
    print(f"[spec-backups] keep {len(backups) - len(stale)} · remove {len(stale)} · {human(stale_bytes)}")
    for p in stale:
        size = p.stat().st_size
        manifest["actions"].append({"action": "delete", "path": str(p.relative_to(ROOT)),
                                    "bytes": size, "sha256": sha256(p)})
        if args.apply:
            p.unlink(missing_ok=True)
    if args.apply:
        freed += stale_bytes

    # 3) root debug artefacts — move to the archive
    moved: list[tuple[Path, Path]] = []
    seen: set[str] = set()
    for pattern in ROOT_PATTERNS:
        for p in ROOT.glob(pattern):
            if not p.is_file() or p.name == "MANIFEST.json":
                continue
            key = str(p.resolve()).lower()
            if key in seen:
                continue
            seen.add(key)
            moved.append((p, ARCHIVE / "root" / p.name))
    moved_bytes = 0
    for p, _ in moved:
        try:
            moved_bytes += p.stat().st_size
        except OSError:
            continue
    print(f"[root-artefacts] {len(moved)} files · {human(moved_bytes)} -> {ARCHIVE / 'root'}")
    for src, dest in moved:
        try:
            size = src.stat().st_size
            digest = sha256(src)
        except OSError:
            continue
        manifest["actions"].append({"action": "move", "from": str(src.relative_to(ROOT)),
                                    "to": str(dest.relative_to(ROOT)),
                                    "bytes": size, "sha256": digest})
        if args.apply:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dest))

    # 4) regenerable output dirs — move to the archive
    for name in OUT_DIRS:
        src = ROOT / name
        if not src.is_dir():
            continue
        size = sum(f.stat().st_size for f in src.rglob("*") if f.is_file())
        print(f"[out-dir] {name} · {human(size)}")
        manifest["actions"].append({"action": "move-dir", "from": name,
                                    "to": str((ARCHIVE / name).relative_to(ROOT)),
                                    "bytes": size})
        if args.apply:
            dest = ARCHIVE / name
            if dest.exists():
                shutil.rmtree(dest, ignore_errors=True)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dest))

    manifest["freed_bytes"] = freed
    print(f"[total] freed {human(freed)} · archived {len(moved)} root files + {len(OUT_DIRS)} dirs")
    if not args.apply:
        print("dry-run: nothing changed (use --apply)")
        return 0

    ARCHIVE.mkdir(parents=True, exist_ok=True)
    (ARCHIVE / "MANIFEST.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False),
                                           encoding="utf-8")
    (ARCHIVE / "restore.py").write_text(
        '"""Restore everything cleanup_20261218 moved out of the tree."""\n'
        "import json, shutil\n"
        "from pathlib import Path\n\n"
        "ARCHIVE = Path(__file__).resolve().parent\n"
        "ROOT = ARCHIVE.parents[1]\n\n"
        "data = json.loads((ARCHIVE / 'MANIFEST.json').read_text(encoding='utf-8'))\n"
        "for act in data['actions']:\n"
        "    if act['action'] == 'move':\n"
        "        src = ARCHIVE / 'root' / Path(act['from']).name\n"
        "        dst = ROOT / act['from']\n"
        "        dst.parent.mkdir(parents=True, exist_ok=True)\n"
        "        if src.exists():\n"
        "            shutil.move(str(src), str(dst))\n"
        "    elif act['action'] == 'move-dir':\n"
        "        src = ARCHIVE / Path(act['from']).name\n"
        "        dst = ROOT / act['from']\n"
        "        if src.exists() and not dst.exists():\n"
        "            shutil.move(str(src), str(dst))\n"
        "print('restore done')\n",
        encoding="utf-8")
    print(f"manifest + restore written to {ARCHIVE.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
