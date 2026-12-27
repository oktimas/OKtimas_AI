"""Chunked + traced test runner (2026-12-23).

Kaam: `scripts/run_tests.py` ki tarah TEMP setup karta hai, lekin suite ko
chhote chunks me chalata hai aur har test se pehle/baad progress log likhta hai.
Isse pata chalta hai kaunsa test hang ya slow hai, aur failures pura list hoti
hain.

Usage:
    python scripts/run_tests_trace.py --chunk-size 100 --chunk-index 0
    python scripts/run_tests_trace.py --list          # only count tests
    python scripts/run_tests_trace.py --grep test_foo # only matching ids

Output:
    _suite_progress.log   (append: START/END per test)
    _suite_chunk_<i>.json (summary + failures for that chunk)
"""
from __future__ import annotations

import argparse
import io
import json
import os
import pathlib
import sys
import time
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP_ROOT = os.path.join(os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"),
                        "oktimas_runs")


def _make_tmp(tag: str) -> str:
    os.makedirs(TMP_ROOT, exist_ok=True)
    # `run_<pid>_...` naming so scripts/disk_cleanup.py liveness guard
    # (_active_pids) recognises this dir as owned by a live test run.
    path = os.path.join(TMP_ROOT, "run_%d_trace_%s_%d" % (os.getpid(), tag, int(time.time())))
    os.makedirs(path, exist_ok=True)
    return path


def _flatten(suite):
    out = []
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            out.extend(_flatten(item))
        else:
            out.append(item)
    return out


class TracedResult(unittest.TestResult):
    def __init__(self, log_fh):
        super().__init__()
        self.log_fh = log_fh
        self.times = {}

    def _log(self, line: str) -> None:
        try:
            self.log_fh.write(line + "\n")
            self.log_fh.flush()
        except Exception:
            pass

    def addFailure(self, test, err):
        self._log("FAIL  %s | %s" % (test.id(), str(err[1])[:200].replace("\n", " ")))
        super().addFailure(test, err)

    def addError(self, test, err):
        self._log("ERROR %s | %s" % (test.id(), str(err[1])[:200].replace("\n", " ")))
        super().addError(test, err)

    def startTest(self, test):
        self._t0 = time.time()
        self._log("START %s" % test.id())
        super().startTest(test)

    def stopTest(self, test):
        dt = time.time() - getattr(self, "_t0", time.time())
        self.times[str(test.id())] = round(dt, 2)
        self._log("END   %s %.2fs" % (test.id(), dt))
        super().stopTest(test)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--chunk-size", type=int, default=100)
    ap.add_argument("--chunk-index", type=int, default=0)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--grep", default="")
    args = ap.parse_args(argv)

    TMP = _make_tmp("c%d" % args.chunk_index)
    os.environ["TEMP"] = TMP
    os.environ["TMP"] = TMP
    os.environ["TMPDIR"] = TMP
    import tempfile  # noqa: E402
    tempfile.tempdir = TMP
    sys.path.insert(0, BASE)
    os.chdir(BASE)

    loader = unittest.TestLoader()
    suite = loader.discover("tests", pattern="test_*.py", top_level_dir=BASE)
    tests = _flatten(suite)
    ids = [t.id() for t in tests]
    if args.grep:
        tests = [t for t in tests if args.grep in t.id()]
    if args.start:
        tests = tests[args.start:]
    if args.list:
        print(len(tests))
        return 0

    total = len(tests)
    lo = args.chunk_index * args.chunk_size
    hi = min(total, lo + args.chunk_size)
    chunk = tests[lo:hi]
    print("total=%d chunk=%d..%d of %d" % (total, lo, hi, total), flush=True)
    if not chunk:
        print("empty chunk")
        return 0

    sub = unittest.TestSuite(chunk)
    log_path = pathlib.Path(BASE) / "_suite_progress.log"
    with open(log_path, "a", encoding="utf-8") as fh:
        fh.write("=== chunk %d pid=%d %s ===\n" % (args.chunk_index, os.getpid(),
                                                    time.strftime("%H:%M:%S")))
        result = TracedResult(fh)
        t0 = time.time()
        sub.run(result)
        elapsed = time.time() - t0

    failures = [{"test": str(t), "kind": tb.strip().splitlines()[-1][:300]}
                for t, tb in list(result.failures) + list(result.errors)]
    summary = {
        "chunk_index": args.chunk_index,
        "chunk_size": args.chunk_size,
        "range": [lo, hi],
        "total_tests": total,
        "ran": result.testsRun,
        "failures": len(result.failures),
        "errors": len(result.errors),
        "skipped": len(result.skipped),
        "elapsed_s": round(elapsed, 1),
        "failed": failures,
        "slowest": sorted(result.times.items(), key=lambda kv: -kv[1])[:8],
    }
    out = pathlib.Path(BASE) / ("_suite_chunk_%d.json" % args.chunk_index)
    out.write_text(json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    print("ran=%d failures=%d errors=%d skipped=%d elapsed=%.1fs" % (
        result.testsRun, len(result.failures), len(result.errors),
        len(result.skipped), elapsed))
    for f in failures[:20]:
        print("  FAIL", f["test"], "|", f["kind"])
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
