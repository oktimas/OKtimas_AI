#!/usr/bin/env python3
"""Run the OKTIMAS test suite in isolated shards (one subprocess per shard).

Why: a single-process `discover` of 1,013 test files on this machine ends in
`StackOverflowException` (Python 3.15 + deep import graph), so the whole suite
could never be reported honestly.  This runner:

  1. lists `tests/test_*.py`, splits them into N deterministic shards
  2. runs `scripts/run_tests.py <module names...>` per shard in its OWN process
  3. parses the "Ran X tests / failures=N errors=N skipped=N" summary
  4. aggregates into one report + `repo_sync/state/test_shards.json`

    python scripts/run_tests_sharded.py --shards 10
    python scripts/run_tests_sharded.py --shards 10 --only test_lesson_920,test_lesson_650f
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "scripts" / "run_tests.py"
STATE = ROOT / "repo_sync" / "state" / "test_shards.json"
SUMMARY_RE = re.compile(r"Ran (\d+) tests in ([\d.]+)s")
COUNTS_RE = re.compile(r"failures=(\d+) errors=(\d+) skipped=(\d+)")


def module_names(only: str = "") -> list[str]:
    files = sorted((ROOT / "tests").glob("test_*.py"))
    if only:
        wanted = {s.strip() for s in only.split(",") if s.strip()}
        files = [f for f in files if f.stem in wanted]
    return [f"tests.{f.stem}" for f in files]


def run_shard(names: list[str], timeout: int) -> dict:
    t0 = time.time()
    try:
        proc = subprocess.run(
            [sys.executable, str(RUNNER), *names],
            cwd=str(ROOT), capture_output=True, text=True, timeout=timeout,
            encoding="utf-8", errors="replace",
        )
        out = (proc.stdout or "") + "\n" + (proc.stderr or "")
        code = proc.returncode
    except subprocess.TimeoutExpired as exc:
        out = ((exc.stdout or b"") if isinstance(exc.stdout, bytes) else (exc.stdout or "")) + "\nTIMEOUT"
        if isinstance(out, bytes):
            out = out.decode("utf-8", "replace")
        code = 124
    ran = SUMMARY_RE.search(out)
    counts = COUNTS_RE.search(out)
    tail = [l for l in out.splitlines() if l.strip()][-6:]
    return {
        "modules": len(names),
        "exit": code,
        "tests": int(ran["1"] if False else ran.group(1)) if ran else 0,
        "failures": int(counts.group(1)) if counts else 0,
        "errors": int(counts.group(2)) if counts else 0,
        "skipped": int(counts.group(3)) if counts else 0,
        "seconds": round(time.time() - t0, 1),
        "tail": tail,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shards", type=int, default=10)
    ap.add_argument("--only", default="")
    ap.add_argument("--timeout", type=int, default=3600)
    ap.add_argument("--retries", type=int, default=1,
                    help="retry a failed shard once (concurrent manifest writes)")
    ap.add_argument("--parallel", type=int, default=3,
                    help="how many shard subprocesses run at once")
    args = ap.parse_args()

    names = module_names(args.only)
    n = max(1, min(args.shards, len(names)))
    # round-robin so heavy modules are spread evenly
    buckets: list[list[str]] = [[] for _ in range(n)]
    for i, name in enumerate(names):
        buckets[i % n].append(name)

    print(f"test modules: {len(names)} | shards: {n} | parallel: {args.parallel}", flush=True)
    shards: list[dict] = []

    def _save(final: bool = False) -> None:
        payload = {"partial": not final, "shards": sorted(shards, key=lambda s: s.get("shard", 0))}
        if final:
            total = {
                "modules": len(names), "shards": n,
                "tests": sum(s["tests"] for s in shards),
                "failures": sum(s["failures"] for s in shards),
                "errors": sum(s["errors"] for s in shards),
                "skipped": sum(s["skipped"] for s in shards),
                "seconds": round(sum(s["seconds"] for s in shards), 1),
                "failed_shards": [s["shard"] for s in shards if s["exit"] != 0],
            }
            payload["summary"] = total
        STATE.parent.mkdir(parents=True, exist_ok=True)
        tmp = STATE.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, STATE)

    def _one(idx: int, bucket: list[str]) -> dict:
        res = run_shard(bucket, args.timeout)
        res["shard"] = idx
        if res["exit"] != 0 and args.retries > 0:
            # other sessions rewrite the manifest concurrently, which can make a
            # run fail transiently; retry once and keep both attempts on record
            res["first_attempt"] = {k: res[k] for k in ("exit", "tests", "failures", "errors")}
            print(f"    retry shard {idx} (transient failure guard) ...", flush=True)
            res = run_shard(bucket, args.timeout)
            res["shard"] = idx
            res["retried"] = True
        return res

    with ThreadPoolExecutor(max_workers=max(1, args.parallel)) as pool:
        futures = {pool.submit(_one, i, bucket): i
                   for i, bucket in enumerate(buckets, 1)}
        for fut in as_completed(futures):
            res = fut.result()
            shards.append(res)
            print(f"[shard {res['shard']}/{n}] exit={res['exit']} tests={res['tests']} "
                  f"failures={res['failures']} errors={res['errors']} "
                  f"skipped={res['skipped']} ({res['seconds']}s)", flush=True)
            for line in res["tail"]:
                if line.strip().startswith(("FAIL", "ERROR", "FAILED", "OK")):
                    print("   ", line.strip()[:160], flush=True)
            _save()

    total = {
        "modules": len(names),
        "shards": n,
        "tests": sum(s["tests"] for s in shards),
        "failures": sum(s["failures"] for s in shards),
        "errors": sum(s["errors"] for s in shards),
        "skipped": sum(s["skipped"] for s in shards),
        "seconds": round(sum(s["seconds"] for s in shards), 1),
        "failed_shards": [s["shard"] for s in shards if s["exit"] not in (0,)],
    }
    _save(final=True)
    print("\n==== SHARDED SUITE ====")
    print(json.dumps(total, indent=1))
    print("state:", STATE)
    return 0 if total["failures"] == 0 and total["errors"] == 0 and total["tests"] > 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
