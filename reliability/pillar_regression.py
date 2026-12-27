#!/usr/bin/env python
"""Mission #43 — Per-pillar regression.

Groups the existing unittest files into OKTIMAS pillars and runs each group
separately, so a failure has an owner. No tests are skipped or rewritten.

Usage:
    python -B -m reliability.pillar_regression run --pillar brain
    python -B -m reliability.pillar_regression run --all --report path.json
"""
from __future__ import annotations

import argparse
import glob
import importlib.util
import io
import json
import os
import sys
import unittest
from typing import Any, Dict, Iterable, List, Optional

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TESTS_DIR = os.path.join(ROOT, "tests")

PILLARS: Dict[str, tuple] = {
    "brain": (
        "test_*brain*.py", "test_*layer*.py", "test_*engine*.py",
        "test_*agent*.py", "test_*memory*.py",
    ),
    "tools": (
        "test_*tool*.py", "test_*integration*.py", "test_*registry*.py",
    ),
    "benchmarks": (
        "test_*bench*.py", "test_*grader*.py", "test_*stats*.py",
    ),
    "desktop": (
        "test_*desktop*.py", "test_*palette*.py", "test_*ui*.py",
        "test_*phase3_phase4*.py",
    ),
    "safety": (
        "test_*safety*.py", "test_*approval*.py", "test_*guardrail*.py",
        "test_*permission*.py",
    ),
    "reliability": (
        "test_*reliab*.py", "test_*flake*.py", "test_*soak*.py",
    ),
}


def _discover(patterns: Iterable[str]) -> List[str]:
    found: set = set()
    for pattern in patterns or ():
        for path in glob.glob(os.path.join(TESTS_DIR, pattern)):
            if os.path.isfile(path):
                found.add(os.path.abspath(path))
    return sorted(found)


def summarize_result(result: Any, files: Iterable[str]) -> Dict[str, Any]:
    """Convert a unittest.TestResult into an honest pillar record."""
    file_list = list(files or [])
    tests_run = int(getattr(result, "testsRun", 0) or 0)
    failures = len(getattr(result, "failures", []) or [])
    errors = len(getattr(result, "errors", []) or [])
    skipped = len(getattr(result, "skipped", []) or [])
    ok = bool(result.wasSuccessful()) if hasattr(result, "wasSuccessful") \
        else (failures == 0 and errors == 0)
    return {
        "tests_run": tests_run,
        "failures": failures,
        "errors": errors,
        "skipped": skipped,
        "ok": ok,
        "files": sorted(str(f) for f in file_list),
        "file_count": len(file_list),
    }


def _default_runner() -> unittest.TextTestRunner:
    return unittest.TextTestRunner(stream=io.StringIO(), verbosity=0)


def run_pillar(name: str,
               patterns: Optional[Iterable[str]] = None,
               files: Optional[Iterable[str]] = None,
               runner: Any = None) -> Dict[str, Any]:
    """Load and run one pillar. ``files`` and ``runner`` are injectable for tests."""
    chosen = list(files) if files is not None else _discover(
        patterns if patterns is not None else PILLARS.get(name, ()))
    suite = unittest.TestSuite()
    if TESTS_DIR not in sys.path:
        sys.path.insert(0, TESTS_DIR)

    for path in chosen:
        if not os.path.isfile(path):
            continue
        mod_name = "_phase5_" + os.path.basename(path).replace(".py", "")
        spec = importlib.util.spec_from_file_location(mod_name, path)
        if spec is None or spec.loader is None:
            continue
        module = importlib.util.module_from_spec(spec)
        sys.modules[mod_name] = module
        try:
            spec.loader.exec_module(module)
            suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(module))
        except Exception as exc:                            # noqa: BLE001
            # A broken import is a regression, not a silent skip.
            suite.addTest(_ImportFailure(mod_name, exc))

    active = runner or _default_runner()
    if hasattr(active, "run"):
        result = active.run(suite)
    else:
        result = active(suite)
    summary = summarize_result(result, chosen)
    summary["pillar"] = name
    return summary


class _ImportFailure(unittest.TestCase):
    def __init__(self, module_name: str, exc: Exception):
        super().__init__("import_failed")
        self._module_name = module_name
        self._exc = exc

    def runTest(self):
        self.fail(f"import {self._module_name} failed: "
                  f"{type(self._exc).__name__}: {str(self._exc)[:200]}")


def run_all(pillars: Optional[Iterable[str]] = None,
            runner: Any = None,
            files_by_pillar: Optional[Dict[str, List[str]]] = None
            ) -> Dict[str, Any]:
    names = list(pillars) if pillars is not None else sorted(PILLARS)
    results = {}
    for name in names:
        specific = None
        if files_by_pillar and name in files_by_pillar:
            specific = files_by_pillar[name]
        results[name] = run_pillar(name, files=specific, runner=runner)
    ok = all(r["ok"] for r in results.values())
    return {
        "ok": ok,
        "pillars": results,
        "failed_pillars": sorted(k for k, v in results.items() if not v["ok"]),
        "total_tests": sum(v["tests_run"] for v in results.values()),
    }


def write_report(report: Dict[str, Any], path: str) -> str:
    target = os.path.abspath(path)
    os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
    with open(target, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
    return target


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="pillar-regression")
    sub = ap.add_subparsers(dest="cmd")
    run = sub.add_parser("run", help="run pillar regression groups")
    run.add_argument("--pillar", default="")
    run.add_argument("--all", action="store_true")
    run.add_argument("--report", default="")
    args = ap.parse_args(argv)

    if args.cmd != "run":
        ap.print_help()
        return 1
    if args.all:
        report = run_all()
    elif args.pillar:
        if args.pillar not in PILLARS:
            print("unknown pillar:", args.pillar, "available:", sorted(PILLARS))
            return 2
        report = {"ok": True, "pillars": {
            args.pillar: run_pillar(args.pillar)}}
        report["failed_pillars"] = [] if report["pillars"][args.pillar]["ok"] \
            else [args.pillar]
        report["total_tests"] = report["pillars"][args.pillar]["tests_run"]
        report["ok"] = not report["failed_pillars"]
    else:
        print("use --pillar NAME or --all")
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.report:
        print("REPORT:", write_report(report, args.report))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
