"""Test runner that also prints the failing test ids (for regression triage).

Same environment handling as scripts/run_tests.py, but on failure it writes the
failing ids + tracebacks to _suite_failures.log so we can tell pre-existing
failures from new ones.

Usage: python scripts/run_tests_report.py [--quick]
"""
from __future__ import annotations

import io
import os
import sys
import time
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = os.path.join(os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"),
                   "oktimas_test_tmp")
os.makedirs(TMP, exist_ok=True)
os.environ["TEMP"] = TMP
os.environ["TMP"] = TMP
os.environ["TMPDIR"] = TMP
import tempfile  # noqa: E402

tempfile.tempdir = TMP
sys.path.insert(0, BASE)
os.chdir(BASE)


def main(argv: list[str]) -> int:
    quick = "--quick" in argv
    pattern = "test_empire_*.py" if quick else "test_*.py"
    loader = unittest.TestLoader()
    suite = loader.discover("tests", pattern=pattern, top_level_dir=BASE)
    t0 = time.time()
    captured = io.StringIO()
    runner = unittest.TextTestRunner(verbosity=0, stream=captured)
    result = runner.run(suite)
    elapsed = time.time() - t0
    bad = list(result.failures) + list(result.errors)
    log = os.path.join(BASE, "_suite_failures.log")
    with open(log, "w", encoding="utf-8") as fh:
        for test, tb in bad:
            fh.write("=== %s\n%s\n\n" % (test.id(), tb))
    print("Ran %d in %.1fs failures=%d errors=%d -> %s" % (
        result.testsRun, elapsed, len(result.failures), len(result.errors), log))
    for test, _tb in bad[:60]:
        print(" FAIL", test.id())
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
