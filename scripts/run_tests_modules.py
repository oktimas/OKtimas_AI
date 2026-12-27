#!/usr/bin/env python3
"""Run every test module in its OWN process, resumably.

The full 1016-module suite cannot run in one process on this machine (Python 3.15
hits a StackOverflowException during discovery), and wide shards (85 modules per
subprocess) were killed by the environment before finishing.  Running one module
per subprocess is the smallest reliable unit:

  * a crash in one module cannot take down the rest
  * progress is saved per module to `repo_sync/state/test_modules_progress.json`
    after every module, so a reset/reboot resumes where it stopped
  * already-passed modules are skipped on the next run (`--resume`, default on)

    python scripts/run_tests_modules.py --workers 2
    python scripts/run_tests_modules.py --workers 2 --limit 20
    python scripts/run_tests_modules.py --status
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "scripts" / "run_tests.py"
STATE = ROOT / "repo_sync" / "state" / "test_modules_progress.json"
SUMMARY_RE = re.compile(r"Ran (\d+) tests in ([\d.]+)s")
COUNTS_RE = re.compile(r"failures=(\d+) errors=(\d+) skipped=(\d+)")
_lock = threading.Lock()


def load_state() -> dict:
    if STATE.exists():
        try:
            return json.loads(STATE.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            pass
    return {"updated": None, "modules": {}}


def save_state(state: dict) -> None:
    with _lock:
        state["updated"] = datetime.now().isoformat(timespec="seconds")
        STATE.parent.mkdir(parents=True, exist_ok=True)
        tmp = STATE.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(state, indent=1, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, STATE)


def modules() -> list[str]:
    return sorted(f"tests.{p.stem}" for p in (ROOT / "tests").glob("test_*.py"))


def run_one(name: str, timeout: int) -> dict:
    t0 = time.time()
    try:
        proc = subprocess.run([sys.executable, str(RUNNER), name], cwd=str(ROOT),
                              capture_output=True, text=True, timeout=timeout,
                              encoding="utf-8", errors="replace")
        out = (proc.stdout or "") + "\n" + (proc.stderr or "")
        code = proc.returncode
    except subprocess.TimeoutExpired as exc:
        out = "\nTIMEOUT"
        code = 124
    ran = SUMMARY_RE.search(out)
    counts = COUNTS_RE.search(out)
    tail = [l for l in out.splitlines() if l.strip()][-4:]
    return {
        "module": name,
        "exit": code,
        "tests": int(ran.group(1)) if ran else 0,
        "failures": int(counts.group(1)) if counts else 0,
        "errors": int(counts.group(2)) if counts else 0,
        "skipped": int(counts.group(3)) if counts else 0,
        "seconds": round(time.time() - t0, 1),
        "tail": tail,
        "ts": datetime.now().isoformat(timespec="seconds"),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--no-resume", action="store_true")
    args = ap.parse_args()

    state = load_state()
    done: dict = state.setdefault("modules", {})
    names = modules()

    def ok(m: dict) -> bool:
        # exit 0 with 0 tests means the module has no TestCase (an empty file) —
        # that is not a failure; a real import error exits non-zero.
        return m.get("exit") == 0 and "tests" in m

    if args.status:
        finished = [n for n in names if ok(done.get(n, {}))]
        empty = [n for n in finished if done[n].get("tests", 0) == 0]
        failed = [n for n in names if n in done and not ok(done[n])]
        pending = [n for n in names if n not in done]
        tests = sum(done[n].get("tests", 0) for n in finished)
        print(f"modules: {len(names)} | passed: {len(finished)} (empty: {len(empty)}) "
              f"| failed: {len(failed)} | pending: {len(pending)} | tests passed so far: {tests}")
        for n in failed[:15]:
            print("  FAIL", n, done[n].get("tail", [""])[-1][:120])
        return 0

    todo = [n for n in names if args.no_resume or not ok(done.get(n, {}))]
    if args.limit:
        todo = todo[: args.limit]
    print(f"modules: {len(names)} | to run: {len(todo)} | workers: {args.workers}", flush=True)

    completed = 0
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = {pool.submit(run_one, n, args.timeout): n for n in todo}
        for fut in as_completed(futures):
            name = futures[fut]
            try:
                res = fut.result()
            except Exception as exc:  # noqa: BLE001
                res = {"module": name, "exit": 99, "tests": 0, "failures": 0,
                       "errors": 1, "skipped": 0, "seconds": 0, "tail": [repr(exc)],
                       "ts": datetime.now().isoformat(timespec="seconds")}
            with _lock:
                done[name] = res
            completed += 1
            mark = "PASS" if ok(res) else "FAIL"
            print(f"[{completed}/{len(todo)}] {mark} {name:<50} tests={res['tests']} "
                  f"fail={res['failures']} err={res['errors']} ({res['seconds']}s)",
                  flush=True)
            if not ok(res):
                for line in res.get("tail", []):
                    print("      ", line[:140], flush=True)
            save_state(state)
    print("done; state:", STATE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
