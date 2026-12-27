#!/usr/bin/env python
"""Mission #41 — Flake Hunter.

Runs a deterministic callable many times, classifies flaky behaviour, and
attaches a bootstrap confidence interval to the pass rate. Built on top of
benchmarks.core.stats (seed 1337) so results are reproducible.

Usage:
    python -B -m reliability.flake_hunter demo
    python -B -m reliability.flake_hunter analyze --runs benchmarks/runs/runs.jsonl
"""
from __future__ import annotations

import argparse
import json
import os
import random
import time
from dataclasses import asdict, dataclass, field
from typing import Any, Callable, Dict, List, Optional

try:
    from benchmarks.core import stats as _stats            # noqa: E402
except Exception:                                          # pragma: no cover
    _stats = None


@dataclass
class Trial:
    run: int
    passed: bool
    duration_s: float
    error: str = ""


@dataclass
class FlakeReport:
    name: str
    runs: int
    passes: int
    failures: int
    flaky: bool
    pass_rate: float
    ci_low: Optional[float]
    ci_high: Optional[float]
    seed: int
    trials: List[Trial] = field(default_factory=list)

    def as_dict(self) -> Dict[str, Any]:
        return asdict(self)


def _bootstrap_pass_rate(values: List[float], seed: int):
    if _stats is not None:
        try:
            return _stats.bootstrap_ci(values, seed=seed)
        except Exception:
            pass
    return None, None


def hunt_callable(fn: Callable[[int, random.Random], Any],
                  name: str = "target",
                  runs: int = 20,
                  seed: int = 1337) -> FlakeReport:
    """Execute ``fn(run_index, rng)`` repeatedly and detect flakiness.

    A target is flaky when it both passes and fails at least once. The global
    RNG is seeded, and a private seeded Random is handed to the callable, so
    the same seed reproduces the same sequence.
    """
    runs = max(1, int(runs))
    random.seed(seed)
    rng = random.Random(seed)
    trials: List[Trial] = []
    passes = failures = 0

    for i in range(1, runs + 1):
        started = time.perf_counter()
        error = ""
        try:
            outcome = fn(i, rng)
            if isinstance(outcome, dict):
                passed = bool(outcome.get("passed", outcome.get("ok", True)))
            else:
                passed = bool(outcome)
        except Exception as exc:                            # noqa: BLE001
            passed = False
            error = f"{type(exc).__name__}: {str(exc)[:180]}"
        duration = round(time.perf_counter() - started, 6)
        trials.append(Trial(i, passed, duration, error))
        if passed:
            passes += 1
        else:
            failures += 1

    rate = round(passes / runs, 4)
    lo, hi = _bootstrap_pass_rate([1.0 if t.passed else 0.0 for t in trials],
                                  seed)
    return FlakeReport(
        name=name,
        runs=runs,
        passes=passes,
        failures=failures,
        flaky=(passes > 0 and failures > 0),
        pass_rate=rate,
        ci_low=lo,
        ci_high=hi,
        seed=seed,
        trials=trials,
    )


def analyze_runs(records: List[Dict[str, Any]],
                 key: str = "task_id",
                 min_runs: int = 3) -> Dict[str, Any]:
    """Group recorded benchmark runs and flag groups with mixed outcomes."""
    grouped: Dict[str, List[int]] = {}
    for rec in records or []:
        if not isinstance(rec, dict):
            continue
        label = str(rec.get(key, "") or "unknown")
        grouped.setdefault(label, []).append(1 if rec.get("passed") else 0)

    summary: Dict[str, Any] = {}
    for label, scores in sorted(grouped.items()):
        n = len(scores)
        c = sum(scores)
        flaky = n >= min_runs and c > 0 and c < n
        summary[label] = {
            "runs": n,
            "passes": c,
            "failures": n - c,
            "pass_rate": round(c / n, 4) if n else 0.0,
            "flaky": flaky,
        }

    all_scores = [s for scores in grouped.values() for s in scores]
    return {
        "groups": summary,
        "flaky_groups": sorted(k for k, v in summary.items() if v["flaky"]),
        "total_runs": len(all_scores),
        "overall_pass_rate": round(sum(all_scores) / len(all_scores), 4)
        if all_scores else 0.0,
        "min_runs": min_runs,
    }


def write_report(report: Any, path: str) -> str:
    """Write a JSON report. Parent folders are created; nothing else changes."""
    target = os.path.abspath(path)
    os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
    payload = report.as_dict() if hasattr(report, "as_dict") else report
    with open(target, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
    return target


def _demo_target(_run: int, rng: random.Random) -> bool:
    return rng.random() < 0.6


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="flake-hunter")
    sub = ap.add_subparsers(dest="cmd")

    demo = sub.add_parser("demo", help="deterministic flake demo")
    demo.add_argument("--runs", type=int, default=40)
    demo.add_argument("--seed", type=int, default=1337)
    demo.add_argument("--report", default="")

    analyze = sub.add_parser("analyze", help="analyze benchmarks runs.jsonl")
    analyze.add_argument("--runs", default="benchmarks/runs/runs.jsonl")
    analyze.add_argument("--key", default="task_id")
    analyze.add_argument("--min-runs", type=int, default=3)
    analyze.add_argument("--report", default="")

    args = ap.parse_args(argv)
    if args.cmd == "demo":
        report = hunt_callable(_demo_target, "demo-flaky", args.runs, args.seed)
        print(json.dumps(report.as_dict(), ensure_ascii=False, indent=2))
        if args.report:
            print("REPORT:", write_report(report, args.report))
        return 0
    if args.cmd == "analyze":
        records = []
        try:
            with open(args.runs, "r", encoding="utf-8") as fh:
                for line in fh:
                    line = line.strip()
                    if line:
                        try:
                            records.append(json.loads(line))
                        except json.JSONDecodeError:
                            continue
        except FileNotFoundError:
            print("NO RUNS FILE:", args.runs)
            return 1
        report = analyze_runs(records, args.key, args.min_runs)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        if args.report:
            print("REPORT:", write_report(report, args.report))
        return 0
    ap.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
