#!/usr/bin/env python
"""Mission #46 — Performance budgets.

Budgets are internal targets, not claims. A missing measurement is reported
as ``not_measured`` and counts as a failure — silence is never a pass.

Usage:
    python -B -m reliability.perf_budget check --measurements path.json
"""
from __future__ import annotations

import argparse
import json
import operator
import os
import time
from dataclasses import asdict, dataclass
from typing import Any, Callable, Dict, Iterable, List, Optional

_COMPARATORS = {
    "<=": operator.le,
    "<": operator.lt,
    ">=": operator.ge,
    ">": operator.gt,
    "==": operator.eq,
}


@dataclass
class Budget:
    name: str
    metric: str
    limit: float
    unit: str = "s"
    comparator: str = "<="

    def evaluate(self, value: Optional[float]) -> Dict[str, Any]:
        if value is None:
            return {
                "name": self.name,
                "metric": self.metric,
                "status": "not_measured",
                "ok": False,
                "reason": "no measurement supplied",
            }
        fn = _COMPARATORS.get(self.comparator)
        if fn is None:
            return {
                "name": self.name,
                "metric": self.metric,
                "status": "invalid_budget",
                "ok": False,
                "reason": f"unknown comparator {self.comparator}",
            }
        passed = bool(fn(float(value), float(self.limit)))
        return {
            "name": self.name,
            "metric": self.metric,
            "measured": float(value),
            "limit": float(self.limit),
            "unit": self.unit,
            "comparator": self.comparator,
            "status": "pass" if passed else "fail",
            "ok": passed,
        }


DEFAULT_BUDGETS: List[Budget] = [
    Budget("full_unittest_duration", "full_unittest_duration_s", 180.0, "s"),
    Budget("eval_task_duration", "eval_task_duration_s", 60.0, "s"),
    Budget("eval_ttft", "eval_ttft_s", 10.0, "s"),
    Budget("flake_rate", "flake_rate", 0.05, "ratio"),
    Budget("security_high", "security_high_findings", 0, "findings"),
    Budget("restore_drill", "restore_drill_duration_s", 30.0, "s"),
]


def check_budgets(measurements: Dict[str, Any],
                  budgets: Optional[Iterable[Budget]] = None) -> Dict[str, Any]:
    active = list(budgets) if budgets is not None else DEFAULT_BUDGETS
    results = [b.evaluate(measurements.get(b.metric)) for b in active]
    return {
        "ok": all(r["ok"] for r in results),
        "checked": len(results),
        "passed": sum(1 for r in results if r["ok"]),
        "failed": sum(1 for r in results if not r["ok"]),
        "results": results,
        "note": "not_measured counts as fail (honesty contract)",
    }


def measure_latency(fn: Callable[..., Any],
                    metric: str,
                    name: Optional[str] = None,
                    args: Optional[tuple] = None,
                    kwargs: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Measure one callable; returns a flat measurement ready for budgets."""
    started = time.perf_counter()
    error = ""
    try:
        fn(*(args or ()), **(kwargs or {}))
    except Exception as exc:                                # noqa: BLE001
        error = f"{type(exc).__name__}: {str(exc)[:200]}"
    elapsed = round(time.perf_counter() - started, 6)
    return {
        "name": name or metric,
        "metric": metric,
        "value": elapsed,
        "unit": "s",
        "error": error,
    }


def write_report(report: Dict[str, Any], path: str) -> str:
    target = os.path.abspath(path)
    os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
    with open(target, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
    return target


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="perf-budget")
    sub = ap.add_subparsers(dest="cmd")

    show = sub.add_parser("show", help="show default budgets")
    check = sub.add_parser("check", help="check measurements JSON")
    check.add_argument("--measurements", required=True,
                       help='JSON like {"eval_ttft_s": 1.2}')
    check.add_argument("--report", default="")

    args = ap.parse_args(argv)
    if args.cmd == "show":
        print(json.dumps([asdict(b) for b in DEFAULT_BUDGETS],
                         ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "check":
        try:
            with open(args.measurements, "r", encoding="utf-8") as fh:
                measurements = json.load(fh)
        except (OSError, json.JSONDecodeError) as exc:
            print("bad measurements file:", str(exc)[:200])
            return 2
        report = check_budgets(measurements)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        if args.report:
            print("REPORT:", write_report(report, args.report))
        return 0 if report["ok"] else 1
    ap.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
