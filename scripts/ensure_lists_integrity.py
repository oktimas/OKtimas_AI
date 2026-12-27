#!/usr/bin/env python3
"""Guard: every list module's repo rows must be present in the manifest.

Several sessions write `brain/data/empire_specs.json` concurrently and a stale
rewrite can silently drop rows (measured: 15 rows of #650F and 8 of #920 vanished
on 2026-12-19).  This script detects that and heals it with the merge-safe seeders
(the 550 anchor prefix is hash-checked inside each seeder, so it cannot shift).

    python scripts/ensure_lists_integrity.py           # check + heal
    python scripts/ensure_lists_integrity.py --check   # report only, exit 1 if broken

Exit code 0 = every list is complete after the run.
"""
from __future__ import annotations

import argparse
import importlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
SPECS = ROOT / "brain" / "data" / "empire_specs.json"

LISTS = (
    ("brain.user_batch_920", "scripts/seed_lesson_920_specs.py"),
    ("brain.user_batch_650f", "scripts/seed_lesson_650f_specs.py"),
)


def check(module_name: str) -> tuple[int, list[str]]:
    module = importlib.import_module(module_name)
    manifest = json.loads(SPECS.read_text(encoding="utf-8"))
    known = {str(r.get("slug", "")).lower() for r in manifest if isinstance(r, dict)}
    missing = [r["slug"] for r in module.repo_rows() if r["slug"].lower() not in known]
    return len(missing), missing


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    broken = {}
    for module_name, seeder in LISTS:
        count, missing = check(module_name)
        print(f"{module_name}: missing {count}")
        for slug in missing[:10]:
            print("   -", slug)
        if count:
            broken[module_name] = seeder

    if not broken:
        print("integrity OK")
        return 0
    if args.check:
        print("BROKEN — run without --check to heal")
        return 1

    for module_name, seeder in broken.items():
        print(f"healing {module_name} via {seeder} ...")
        proc = subprocess.run([sys.executable, str(ROOT / seeder)], cwd=str(ROOT),
                              capture_output=True, text=True, encoding="utf-8",
                              errors="replace")
        print((proc.stdout or "").strip().splitlines()[-1] if proc.stdout else "(no output)")
    subprocess.run([sys.executable, str(ROOT / "scripts" / "gen_empire_modules.py")],
                   cwd=str(ROOT), capture_output=True, text=True)
    still = 0
    for module_name, _seeder in LISTS:
        count, _ = check(module_name)
        still += count
        print(f"{module_name}: missing after heal = {count}")
    return 0 if still == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
