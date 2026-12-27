#!/usr/bin/env python
"""repo911 refresh + CI gate — one command for the whole 911 system.

`--check` is the CI mode: it verifies the *invariants* and exits non-zero on
drift, so a future change can never silently break the 911 fleet.

`--full` regenerates every derived artefact in dependency order.

Usage
-----
    python scripts/repo911_refresh.py --check      # CI gate (fast, read-only)
    python scripts/repo911_refresh.py --full       # rebuild everything
    python scripts/repo911_refresh.py --full --no-network   # skip GitHub API
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable
DOCS = ROOT / "docs" / "repo911"
BRAIN = ROOT / "brain"
TESTS = ROOT / "tests"
SCRIPTS = ROOT / "scripts"

MANIFEST = DOCS / "MANIFEST.json"
UPSTREAM = DOCS / "UPSTREAM.json"
STATE = DOCS / "STATE.json"
INDEX = DOCS / "INDEX.json"
LICENCES = DOCS / "LICENSES.json"
CAPS = DOCS / "CAPABILITIES.json"
REGISTRY = BRAIN / "tool_registry.py"


def load(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return None


def check() -> list[str]:
    """Return a list of failures (empty == healthy)."""
    problems: list[str] = []

    manifest = load(MANIFEST)
    if not isinstance(manifest, list) or len(manifest) != 911:
        problems.append(f"MANIFEST.json: expected 911 entries, got "
                        f"{len(manifest) if isinstance(manifest, list) else 'unreadable'}")
        manifest = []

    if manifest:
        nums = [r["number"] for r in manifest]
        if nums != list(range(1, 912)):
            problems.append("MANIFEST.json: numbering is not contiguous 1..911")
        urls = [r["url"] for r in manifest]
        if len(set(urls)) != len(urls):
            problems.append("MANIFEST.json: duplicate upstream url")
        gone = [r for r in manifest if r.get("upstream_gone")]
        if len(gone) != 6:
            problems.append(f"MANIFEST.json: expected 6 upstream_gone repos, found {len(gone)}")
        corrected = [r for r in manifest if r.get("correction")]
        if len(corrected) != 3:
            problems.append(f"MANIFEST.json: expected 3 verified corrections, found {len(corrected)}")

    # adapter fleet
    import re
    rx = re.compile(r"^repo911_(\d+)_.+\.py$")
    found: set[int] = set()
    legacy: list[str] = []
    for entry in BRAIN.glob("repo911_*.py"):
        m = rx.match(entry.name)
        if not m:
            continue
        found.add(int(m.group(1)))
        head = entry.read_text(encoding="utf-8", errors="replace")
        if "repo911_core" not in head:
            legacy.append(entry.name)
    if len(found) != 911:
        missing = sorted(set(range(1, 912)) - found)
        problems.append(f"adapters: {len(found)}/911 declared; missing {missing[:10]}")
    if legacy:
        problems.append(f"adapters: {len(legacy)} legacy (non-core) modules remain: {legacy[:5]}")

    # registry
    text = REGISTRY.read_text(encoding="utf-8", errors="ignore")
    if '"repo911"' not in text:
        problems.append('tool_registry: TOOLS["repo911"] is not registered')

    # derived artefacts
    for path, expected, label in (
        (UPSTREAM, 911, "UPSTREAM.json"),
        (LICENCES, 911, "LICENSES.json"),
        (CAPS, 911, "CAPABILITIES.json"),
        (STATE, 911, "STATE.json"),
    ):
        data = load(path)
        size = len(data) if isinstance(data, (list, dict)) else 0
        if size != expected:
            problems.append(f"{label}: expected {expected} records, got {size}")

    idx = load(INDEX)
    if not isinstance(idx, dict) or len(idx) < 100:
        # INDEX.json is derived data and is gitignored (11 MB, > precommit limit),
        # so a fresh checkout legitimately starts without it.
        problems.append(
            "INDEX.json: missing/too small — rebuild with "
            "`python scripts/repo911_fetch_readmes.py` then "
            "`python scripts/repo911_build_index.py`")

    clonemap = load(DOCS / "CLONEMAP.json")
    if not isinstance(clonemap, dict) or not (clonemap.get("roots")):
        problems.append("CLONEMAP.json: missing or empty (run scripts/repo911_clone_scan.py)")

    if not (TESTS / "test_repo911_contract.py").is_file():
        problems.append("tests: test_repo911_contract.py missing")

    return problems


def run(script: str, *args: str) -> int:
    cmd = [PY, str(SCRIPTS / script), *args]
    print(f"\n>>> {' '.join(cmd[1:])}")
    proc = subprocess.run(cmd, cwd=str(ROOT))
    return proc.returncode


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--no-network", action="store_true")
    ap.add_argument("--with-tests", action="store_true")
    args = ap.parse_args()

    if args.check or not args.full:
        problems = check()
        if problems:
            print(f"repo911 CI: FAIL ({len(problems)} problem(s))")
            for p in problems:
                print(f"  - {p}")
            return 1
        print("repo911 CI: OK — 911/911 adapters, all shared-core, registry wired, "
              "artefacts consistent")
        return 0

    steps = [("repo911_manifest.py", ()), ("repo911_audit.py", ())]
    if not args.no_network:
        steps.insert(0, ("repo911_verify_upstream.py", ()))
    steps += [
        ("repo911_build_index.py", ()),
        ("repo911_licenses.py", ()),
        ("repo911_capabilities.py", ("--probe-imports",)),
        ("repo911_audit.py", ()),
    ]
    failed = []
    for script, script_args in steps:
        if run(script, *script_args) != 0:
            failed.append(script)

    if args.with_tests:
        print("\n>>> unittest discover test_repo911_*.py")
        proc = subprocess.run(
            [PY, "-m", "unittest", "discover", "-s", "tests", "-p", "test_repo911_*.py"],
            cwd=str(ROOT))
        if proc.returncode != 0:
            failed.append("tests")

    problems = check()
    print("\n=== CI gate ===")
    if failed:
        print(f"steps failed: {failed}")
    if problems:
        for p in problems:
            print(f"  - {p}")
        return 1
    print("refresh complete — CI gate OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
