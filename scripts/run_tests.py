"""OKTIMAS test runner — tests ko actually chalne layak banata hai.

Masla: is machine par TEMP OneDrive/DSH sandbox ke andar point karta hai jahan
`tempfile` ko likhne ki ijazat nahi. Nateeja: suite ke hazaron tests
PermissionError se "fail" dikhte hain, halanki code theek hai. Ye runner:

  1. TEMP/TMP ko workspace ke andar `.tmp_test/` par set karta hai (writable)
  2. unittest discover chalata hai
  3. summary + failure categories print karta hai
  4. log UTF-8 me likhta hai (encoding ka jhanjhat khatam)

Usage:
    python scripts/run_tests.py
    python scripts/run_tests.py tests.test_core_resilience
    python scripts/run_tests.py -s tests -p "test_*.py"
"""
from __future__ import annotations

import collections
import io
import os
import pathlib
import re
import shutil
import sys
import time
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# TEMP ko OneDrive ke BAHAR rakho: OneDrive folder me os.replace (atomic save)
# WinError 5 deta hai — tests jhoote fail hote hain. (2026-11-28)
#
# Har run ka apna temp dir, aur run ke baad delete. Warna tests ke chhode hue
# files jama hote rehte hain (2026-12-06: 50,078 files / 486 MB) aur disk bhar
# jane par poora suite ENOSPC (Errno 28) se jhoota RED ho jata hai.
TMP_ROOT = os.path.join(os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"),
                        "oktimas_runs")
# purane runner-scripts (filtered/bymodule/report) abhi bhi yahan likhte hain;
# un ka stale kachra is run ke shuru me saaf kiya jata hai
LEGACY_TMP_ROOT = os.path.join(os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"),
                               "oktimas_test_tmp")
STALE_SECONDS = 6 * 3600


def _prune_stale(root, max_age=STALE_SECONDS, keep=None):
    """Purane runs ka kachra hatao; is run ka dir chhoro."""
    now = time.time()
    try:
        entries = list(os.scandir(root))
    except OSError:
        return
    for entry in entries:
        try:
            if keep and entry.path == keep:
                continue
            if now - entry.stat().st_mtime <= max_age:
                continue
            if entry.is_dir(follow_symlinks=False):
                shutil.rmtree(entry.path, ignore_errors=True)
            else:
                os.remove(entry.path)
        except OSError:
            pass


def _make_tmp():
    """Per-run temp dir — APNE folder me, taake koi cleanup ise na uda sake.

    2026-12-16: `scripts/disk_cleanup.py` ne poora `oktimas_test_tmp` rmtree kar
    diya jab isi machine par doosre session ka suite chal raha tha -> 231 tests
    FileNotFoundError se "fail" hue jabke code theek tha. Ab har run apne
    `oktimas_runs/run_<pid>_<ts>` me rehta hai, aur cleanup sirf stale + dead-pid
    dirs hatata hai.
    """
    os.makedirs(TMP_ROOT, exist_ok=True)
    path = os.path.join(TMP_ROOT, "run_%d_%d" % (os.getpid(), int(time.time())))
    os.makedirs(path, exist_ok=True)
    _prune_stale(TMP_ROOT, keep=path)
    _prune_stale(LEGACY_TMP_ROOT)
    return path


TMP = _make_tmp()
os.environ["TEMP"] = TMP
os.environ["TMP"] = TMP
os.environ["TMPDIR"] = TMP
import tempfile  # noqa: E402  (env ke baad import zaroori)

tempfile.tempdir = TMP
sys.path.insert(0, BASE)
os.chdir(BASE)


def _cleanup_tmp():
    """Is run ka dir hatao, phir 6h se purana kachra bhi (live runs safe)."""
    shutil.rmtree(TMP, ignore_errors=True)
    _prune_stale(TMP_ROOT)


def main(argv: list[str]) -> int:
    start_dir = "tests"
    pattern = "test_*.py"
    names: list[str] = []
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
    if names:
        suite = loader.loadTestsFromNames(names)
    else:
        suite = loader.discover(start_dir, pattern=pattern, top_level_dir=BASE)

    t0 = time.time()
    original_stdout = sys.stdout
    original_stderr = sys.stderr
    captured = io.StringIO()
    runner = unittest.TextTestRunner(verbosity=0, stream=captured)
    try:
        sys.stdout = captured
        sys.stderr = captured
        result = runner.run(suite)
    finally:
        sys.stdout = original_stdout
        sys.stderr = original_stderr
    elapsed = time.time() - t0

    failures = list(result.failures) + list(result.errors)
    kinds = collections.Counter()
    for _test, tb in failures:
        last = "<unknown>"
        for line in reversed(tb.strip().splitlines()):
            m = re.match(r"^([A-Za-z_][\w\.]*(?:Error|Exception))\b", line.strip())
            if m:
                last = m.group(1)
                break
        kinds[last] += 1

    print("\n" + "=" * 62)
    print(f"Ran {result.testsRun} tests in {elapsed:.1f}s")
    print(f"failures={len(result.failures)} errors={len(result.errors)} "
          f"skipped={len(result.skipped)}")
    if kinds:
        print("top failure types:")
        for k, v in kinds.most_common(10):
            print(f"  {v:5} {k}")
    if failures:
        try:
            import json as _json
            dump = [{"test": str(tc), "kind": tb.strip().splitlines()[-1][:300]}
                    for tc, tb in failures]
            (pathlib.Path(__file__).resolve().parents[1]
             / "_suite_failures.json").write_text(
                _json.dumps(dump, indent=1, ensure_ascii=False), encoding="utf-8")
        except Exception:
            pass
    print("TEMP used:", os.environ.get("TEMP"))
    print("=" * 62)
    _cleanup_tmp()
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
