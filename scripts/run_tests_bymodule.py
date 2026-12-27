"""Run every test module in its own subprocess, with a hard per-module timeout.

Why: a plain `unittest discover` run dies silently when one test blocks on a
network socket (observed twice: `test_mind` provider calls). Running each module
in a fresh process isolates that, and the timeout names the guilty module instead
of freezing the whole suite.

Output: one line per module plus an aggregate summary:
    TOTAL <tests> ok=<n> failed=<n> errors=<n> timed_out=<n>

Usage:
    python scripts/run_tests_bymodule.py                 # 4 workers, 180s timeout
    python scripts/run_tests_bymodule.py --workers 6 --timeout 240
"""
from __future__ import annotations

import argparse
import concurrent.futures
import os
import re
import subprocess
import sys
import time
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
TMP = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "oktimas_test_tmp"
TMP.mkdir(parents=True, exist_ok=True)
ENV = dict(os.environ)
ENV.update({"TEMP": str(TMP), "TMP": str(TMP), "TMPDIR": str(TMP),
            "PYTHONIOENCODING": "utf-8"})

SUMMARY_RE = re.compile(r"^Ran (\d+) tests? in", re.M)


def module_name(path: Path) -> str:
    return "tests." + path.stem


def run_one(module: str, timeout: int) -> dict:
    started = time.time()
    try:
        proc = subprocess.run([sys.executable, "-m", "unittest", module],
                              cwd=str(BASE), env=ENV, timeout=timeout,
                              capture_output=True, text=True, errors="replace")
        elapsed = time.time() - started
        out = (proc.stdout or "") + (proc.stderr or "")
        match = SUMMARY_RE.search(out)
        tests = int(match.group(1)) if match else 0
        failed = len(re.findall(r"^FAIL: ", out, re.M))
        errors = len(re.findall(r"^ERROR: ", out, re.M))
        # Python unittest returns exit code 5 ("NO TESTS RAN") for modules
        # that contain no unittest-collectable tests (e.g. pytest-style or
        # plain-script test modules). That is not a failure — report it
        # honestly via `no_tests_ran`, don't count it as a bad module.
        no_tests_ran = "NO TESTS RAN" in out
        ok = proc.returncode == 0 or (proc.returncode == 5 and no_tests_ran)
        return {"module": module, "tests": tests, "failed": failed, "errors": errors,
                "timeout": False, "seconds": round(elapsed, 1),
                "no_tests_ran": no_tests_ran,
                "ok": ok, "detail": out[-1500:] if proc.returncode and not ok else ""}
    except subprocess.TimeoutExpired:
        return {"module": module, "tests": 0, "failed": 0, "errors": 0,
                "timeout": True, "seconds": timeout, "ok": False,
                "detail": "TIMEOUT after %ds" % timeout}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--timeout", type=int, default=180)
    ap.add_argument("--only", default="")
    ap.add_argument("--modules", default="",
                    help="comma-separated exact module names (overrides discovery)")
    args = ap.parse_args()

    paths = sorted((BASE / "tests").glob("test_*.py"))
    modules = [module_name(p) for p in paths]
    if args.modules:
        modules = [m.strip() for m in args.modules.split(",") if m.strip()]
    if args.only:
        modules = [m for m in modules if args.only.lower() in m.lower()]
    print("modules=%d workers=%d timeout=%ds" % (len(modules), args.workers, args.timeout),
          flush=True)

    results = []
    totals = {"tests": 0, "failed": 0, "errors": 0, "timeouts": 0,
              "no_tests_ran": 0, "bad_modules": []}
    started = time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = {pool.submit(run_one, m, args.timeout): m for m in modules}
        for index, future in enumerate(concurrent.futures.as_completed(futures), 1):
            row = future.result()
            results.append(row)
            totals["tests"] += row["tests"]
            totals["failed"] += row["failed"]
            totals["errors"] += row["errors"]
            if row.get("no_tests_ran"):
                totals["no_tests_ran"] += 1
            if row["timeout"]:
                totals["timeouts"] += 1
            if not row["ok"]:
                totals["bad_modules"].append(row)
                flag = "TIMEOUT" if row["timeout"] else "FAILED"
                print("%-7s %-52s tests=%-4d fail=%d err=%d %5.1fs"
                      % (flag, row["module"], row["tests"], row["failed"], row["errors"],
                         row["seconds"]), flush=True)
            if index % 25 == 0:
                print("  progress %d/%d modules  tests=%d failures=%d"
                      % (index, len(modules), totals["tests"],
                         totals["failed"] + totals["errors"]), flush=True)

    elapsed = time.time() - started
    print("\n" + "=" * 70)
    print("MODULES %d | elapsed %.1fs | tests %d | failures %d | errors %d | timeouts %d"
          % (len(modules), elapsed, totals["tests"], totals["failed"], totals["errors"],
             totals["timeouts"]))
    print("TOTAL %d ok=%d failed=%d errors=%d timed_out=%d no_tests_ran=%d"
          % (totals["tests"], len(modules) - len(totals["bad_modules"]),
             totals["failed"], totals["errors"], totals["timeouts"],
             totals["no_tests_ran"]))
    if totals["bad_modules"]:
        print("\nBAD MODULES:")
        for row in totals["bad_modules"]:
            print("-", row["module"], "(timeout)" if row["timeout"] else "(failed)")
            if row["detail"]:
                tail = "\n".join(row["detail"].splitlines()[-12:])
                print(tail)
    print("=" * 70)
    return 0 if not totals["bad_modules"] else 1


if __name__ == "__main__":
    raise SystemExit(main())