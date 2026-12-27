"""Diagnostic: full traceback dump for the OSError (Errno 28) test errors."""
from __future__ import annotations

import collections
import io
import os
import sys
import time
import traceback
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

OUT = os.path.join(BASE, "logs", "test_diag.txt")


def main(argv):
    start_dir = "tests"
    pattern = "test_*.py"
    names = []
    i = 0
    while i < len(argv):
        if argv[i] == "-s" and i + 1 < len(argv):
            start_dir = argv[i + 1]
            i += 2
        elif argv[i] == "-p" and i + 1 < len(argv):
            pattern = argv[i + 1]
            i += 2
        else:
            names.append(argv[i])
            i += 1

    loader = unittest.TestLoader()
    suite = (loader.loadTestsFromNames(names) if names
             else loader.discover(start_dir, pattern=pattern, top_level_dir=BASE))

    t0 = time.time()
    captured = io.StringIO()
    runner = unittest.TextTestRunner(verbosity=0, stream=captured)
    o_out, o_err = sys.stdout, sys.stderr
    try:
        sys.stdout = captured
        sys.stderr = captured
        result = runner.run(suite)
    finally:
        sys.stdout, sys.stderr = o_out, o_err

    lines = []
    lines.append("elapsed=%.1fs ran=%d failures=%d errors=%d" % (
        time.time() - t0, result.testsRun, len(result.failures), len(result.errors)))
    lines.append("=" * 78)

    enospc = []
    other = []
    for test, tb in result.failures + result.errors:
        if "Errno 28" in tb or "No space left" in tb:
            enospc.append((test, tb))
        else:
            other.append((test, tb))

    lines.append("ENOSPC errors: %d" % len(enospc))
    sites = collections.Counter()
    for test, tb in enospc:
        frames = traceback.extract_tb(test.__class__ and None) if False else None
        for ln in tb.splitlines():
            s = ln.strip()
            if s.startswith('File "'):
                sites[s] += 1
    lines.append("--- top ENOSPC traceback lines ---")
    for site, n in sites.most_common(25):
        lines.append("%5d  %s" % (n, site))

    lines.append("")
    lines.append("--- first 3 ENOSPC full tracebacks ---")
    for test, tb in enospc[:3]:
        lines.append("### %s" % test.id())
        lines.append(tb[-3000:])

    lines.append("")
    lines.append("--- all non-ENOSPC failures/errors (%d) full ---" % len(other))
    for test, tb in other:
        lines.append("### %s" % test.id())
        lines.append(tb[-2500:])

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("\n".join(lines[:60]))
    print("\nFull dump -> %s" % OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
