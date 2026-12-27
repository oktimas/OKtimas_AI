"""Zero-LLM golden suite runner for OKTIMAS.

Runs a fixed allowlist of offline test modules (no model calls, no network) and
writes a machine-readable report so capability claims can be checked instead of
trusted. Usage:

    python tests/run_golden.py            # run the allowlist
    python tests/run_golden.py --list     # show the allowlist
    python tests/run_golden.py -v         # verbose unittest output
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

GOLDEN_MODULES = [
    "tests.test_email_intel",
    "tests.test_tool_wiring",
    "tests.test_wave28_layers",
    "tests.test_tool_namespaces",
    "tests.test_finance_digest_pipeline",
]

REPORT_JSON = os.path.join(ROOT, "tests", "golden_report.json")


def run(verbose: bool = False) -> dict:
    started = time.time()
    suite = unittest.defaultTestLoader.loadTestsFromNames(GOLDEN_MODULES)
    runner = unittest.TextTestRunner(verbosity=2 if verbose else 1)
    result = runner.run(suite)
    elapsed = round(time.time() - started, 2)
    report = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "modules": GOLDEN_MODULES,
        "tests_run": result.testsRun,
        "failures": len(result.failures),
        "errors": len(result.errors),
        "skipped": len(result.skipped),
        "ok": result.wasSuccessful(),
        "seconds": elapsed,
        "details": [
            {"test": str(case), "message": msg[:800]}
            for case, msg in (result.failures + result.errors)
        ],
    }
    with open(REPORT_JSON, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="OKTIMAS zero-LLM golden suite")
    parser.add_argument("--list", action="store_true", help="list modules and exit")
    parser.add_argument("-v", "--verbose", action="store_true")
    args = parser.parse_args()

    if args.list:
        print("\n".join(GOLDEN_MODULES))
        return 0

    report = run(verbose=args.verbose)
    status = "OK" if report["ok"] else "FAILED"
    print(f"\nGOLDEN {status}: {report['tests_run']} tests, "
          f"{report['failures']} failures, {report['errors']} errors, "
          f"{report['skipped']} skipped in {report['seconds']}s")
    print(f"report: {REPORT_JSON}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
