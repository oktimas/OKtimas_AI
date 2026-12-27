#!/usr/bin/env python
"""Quarantine junk safely — move, never delete.

Hassan's rule: "koi cheez fazool ho to delete ya sahi karo" plus the standing
safety rule that deletion must be reversible. So this tool MOVES debris into
`_quarantine/hygiene_<stamp>/`, writes a manifest with sizes + sha256, and emits
a restore script. Nothing is ever removed.

Usage
-----
    python scripts/oktimas_quarantine.py --plan          # show what would move
    python scripts/oktimas_quarantine.py --apply         # move + manifest
    python scripts/oktimas_quarantine.py --restore <stamp>   # undo a batch
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUARANTINE = ROOT / "_quarantine"

#: root-level debris patterns found by scripts/oktimas_hygiene_audit.py
PATTERNS = [
    re.compile(r"^\.tmp_.*\.py$"),
    re.compile(r"^_runner\d*\.(err|log)$"),
    re.compile(r"^_final_verify.*\.err$"),
    re.compile(r"^_run_until_complete\.log$"),
    re.compile(r"^_missing_ops.*\.txt$"),
    re.compile(r"^(skidl_REPL|test_repo\d+_\w+|suite_details|run_tests)\.(erc|log)$"),
    re.compile(r"^null$"),
    re.compile(r"^.+\.onedrive-backup$"),
    re.compile(r"^(problem_out|__main___out|run_tests_out|suite_details_out)$"),
]
#: never touch these even if a pattern matches
NEVER = {"docs", "brain", "tools", "scripts", "tests", "api", "memory", "memory-bank",
         "security", "reliability", "benchmarks", "installer", "secrets", "_quarantine",
         "_archive", "repos", "external", "skills", "skills_world", "vendor", "_vendor",
         "_pylibs", "node_modules", "data", "db", "logs", "models", "projects", "roadmap",
         "monitoring", "communication", "retrieval", "frontend", "lib", "migrations",
         "output", "temp", "files", "github_research", "projects", "imported_from_desktop"}


def candidates() -> list[Path]:
    found: list[Path] = []
    for entry in ROOT.iterdir():
        if entry.name in NEVER or entry.name in {".git", ".vscode", ".agents",
                                                 ".agent-cache"}:
            continue
        if any(p.match(entry.name) for p in PATTERNS):
            found.append(entry)
    return sorted(found)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def describe(path: Path) -> dict:
    if path.is_file():
        return {"kind": "file", "bytes": path.stat().st_size, "sha256": sha256(path)}
    total = 0
    count = 0
    for f in path.rglob("*"):
        if f.is_file():
            try:
                total += f.stat().st_size
                count += 1
            except OSError:
                pass
    return {"kind": "dir", "bytes": total, "files": count}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--restore", default="")
    args = ap.parse_args()

    if args.restore:
        batch = QUARANTINE / f"hygiene_{args.restore}"
        manifest_path = batch / "MANIFEST.json"
        if not manifest_path.is_file():
            print(f"no manifest at {manifest_path}")
            return 1
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        restored = 0
        for row in manifest["items"]:
            src = batch / row["name"]
            dst = ROOT / row["name"]
            if src.exists() and not dst.exists():
                shutil.move(str(src), str(dst))
                restored += 1
        print(f"restored {restored}/{len(manifest['items'])} items from {batch}")
        return 0

    items = candidates()
    total_bytes = sum(describe(p)["bytes"] for p in items)
    print(f"candidates: {len(items)} ({total_bytes/1024/1024:.1f} MB)")
    for p in items:
        info = describe(p)
        extra = f", {info.get('files', 0)} files" if info["kind"] == "dir" else ""
        print(f"  {p.name:44} {info['bytes']/1024:9.1f} KB  [{info['kind']}{extra}]")

    if args.plan or not args.apply:
        return 0

    stamp = time.strftime("%Y%m%d_%H%M%S")
    batch = QUARANTINE / f"hygiene_{stamp}"
    batch.mkdir(parents=True, exist_ok=True)
    manifest = {"stamp": stamp, "created": time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                                         time.gmtime()),
                "note": "moved from repo root by scripts/oktimas_quarantine.py; "
                        "restore with --restore " + stamp,
                "items": []}
    moved = 0
    for p in items:
        info = describe(p)
        info.update({"name": p.name, "from": str(p)})
        try:
            shutil.move(str(p), str(batch / p.name))
            manifest["items"].append(info)
            moved += 1
        except OSError as exc:
            print(f"  SKIP {p.name}: {exc}")
    (batch / "MANIFEST.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    (batch / f"RESTORE_{stamp}.ps1").write_text(
        "python scripts\\oktimas_quarantine.py --restore " + stamp + "\n",
        encoding="utf-8")
    print(f"moved {moved}/{len(items)} items into {batch}")
    print(f"restore: python scripts/oktimas_quarantine.py --restore {stamp}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
