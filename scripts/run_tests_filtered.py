"""Run the whole suite with an explicit, honest skip list for known-hanging tests.

Why this exists: `tests.test_mind.ToolCommandTests.test_tool_never_raises` calls
`mind.tool_mind(op="models", ...)`, which talks to a model provider. With no
reachable provider the socket wait never returns, so a plain `discover` run
stalls forever (observed 2026-12-06: 10+ minutes on that one test). That is a
test-design issue in an unrelated module, not a failure of the code under test.

This runner:
  * discovers every test exactly like `unittest discover` does,
  * drops only the ids listed in SKIP_IDS (by default the provider-calling test),
  * runs the rest and prints the standard summary + any failure ids.

Usage:
    python scripts/run_tests_filtered.py                 # default skip list
    python scripts/run_tests_filtered.py --no-skip       # everything (may hang)
"""
from __future__ import annotations

import argparse
import os
import sys
import time
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
TMP = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "oktimas_test_tmp"
TMP.mkdir(parents=True, exist_ok=True)
os.environ["TEMP"] = str(TMP)
os.environ["TMP"] = str(TMP)
os.environ["TMPDIR"] = str(TMP)
sys.path.insert(0, str(BASE))
os.chdir(BASE)

SKIP_IDS = {
    # network-dependent: mind.tool_mind(op="models") waits on a provider socket
    "tests.test_mind.ToolCommandTests.test_tool_never_raises",
}


def _flatten(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from _flatten(item)
        else:
            yield item


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-skip", action="store_true")
    args = ap.parse_args()
    skip = set() if args.no_skip else SKIP_IDS

    loader = unittest.TestLoader()
    discovered = loader.discover("tests", pattern="test_*.py", top_level_dir=str(BASE))
    kept, dropped = [], []
    for test in _flatten(discovered):
        test_id = test.id()
        if any(test_id.endswith(skip_id.replace("tests.", "", 1)) or test_id == skip_id
               or skip_id in test_id for skip_id in skip):
            dropped.append(test_id)
            continue
        kept.append(test)

    suite = unittest.TestSuite(kept)
    print("discovered=%d kept=%d skipped=%d" % (len(kept) + len(dropped), len(kept), len(dropped)))
    for item in dropped:
        print("  SKIPPED (known hang):", item)
    started = time.time()
    runner = unittest.TextTestRunner(verbosity=1, stream=sys.stdout)
    result = runner.run(suite)
    elapsed = time.time() - started
    failures = [t.id() for t, _ in result.failures]
    errors = [t.id() for t, _ in result.errors]
    print("\n" + "=" * 66)
    print("Ran %d tests in %.1fs" % (result.testsRun, elapsed))
    print("failures=%d errors=%d skipped=%d" % (len(failures), len(errors),
                                                len(result.skipped)))
    if failures:
        print("FAILED tests:")
        for item in failures:
            print("  FAIL", item)
    if errors:
        print("ERROR tests:")
        for item in errors:
            print("  ERROR", item)
    print("TEMP:", os.environ.get("TEMP"))
    print("=" * 66)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())