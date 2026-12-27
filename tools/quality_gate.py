#!/usr/bin/env python3
"""OKTIMAS Quality Gate — professionalism checker.

Usage: python tools/quality_gate.py
Runs every check; exits non-zero if ANY check fails. Work is done only
when this passes — adhoora kaam professional nahi hota.
"""
from __future__ import annotations

import ast
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _has_real_bare_except(path: Path) -> bool:
    """AST-parse the file; true only for actual `except:` clauses.

    String literals and comments that *mention* 'except:' are ignored —
    AST sees code, not prose.
    """
    try:
        tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
    except SyntaxError:
        return False  # unparseable file is a different check's problem
    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler) and node.type is None:
            return True
    return False


def check_tests() -> tuple[bool, str]:
    """Run the full test suite."""
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests", "-q", "--no-header"],
        cwd=ROOT, capture_output=True, text=True, timeout=900,
    )
    tail = (result.stdout or "").strip().splitlines()[-1:] or ["?"]
    ok = result.returncode == 0
    return ok, tail[0]


def check_no_bare_except() -> tuple[bool, str]:
    """Flag real bare-except clauses in code (AST-verified)."""
    offenders: list[str] = []
    for folder in ("brain", "tools"):
        for path in sorted((ROOT / folder).rglob("*.py")):
            if "__pycache__" in path.parts:
                continue
            if _has_real_bare_except(path):
                offenders.append(str(path.relative_to(ROOT)))
    if offenders:
        return False, "real bare except in: " + ", ".join(offenders[:5])
    return True, "clean"


def check_changelog() -> tuple[bool, str]:
    """CHANGELOG.md must exist and have at least one entry."""
    path = ROOT / "CHANGELOG.md"
    if not path.exists():
        return False, "CHANGELOG.md missing"
    text = path.read_text(encoding="utf-8")
    if "## [" not in text:
        return False, "no version entries"
    return True, f"{text.count('## [')} entries"


CHECKS = [check_tests, check_no_bare_except, check_changelog]


def main() -> int:
    """Run all quality checks; return shell exit code."""
    print("═" * 46)
    print(" OKTIMAS QUALITY GATE")
    print("═" * 46)
    failures = 0
    for check in CHECKS:
        name = check.__doc__ or check.__name__
        try:
            ok, detail = check()
        except Exception as exc:  # noqa: BLE001 — gate must not crash
            ok, detail = False, f"gate error: {exc}"
        status = "PASS" if ok else "FAIL"
        if not ok:
            failures += 1
        print(f" [{status}] {name.strip()} — {detail}")
    print("═" * 46)
    if failures:
        print(f" ✗ {failures} check(s) failed — work is NOT done")
        return 1
    print(" ✓ All checks passed — top-level standard met")
    return 0


if __name__ == "__main__":
    sys.exit(main())
