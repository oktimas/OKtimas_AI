#!/usr/bin/env python
"""Mission #42 — Eval Harness wrapper around the existing benchmark engine.

Does NOT create a second benchmark system. It calls
``benchmarks.core.runner.run_suite`` and adds reliability summaries:
pass@1/pass@k, cost, duration, failure breakdown, and anti-cheat flags.

LLM agents stay gated behind OKTIMAS_ALLOW_LLM=1 / --allow-llm. The wrapper
never enables that gate by itself.

Usage:
    python -B -m reliability.eval_harness run --repeats 3
    python -B -m reliability.eval_harness summary
"""
from __future__ import annotations

import argparse
import json
import os
from collections import Counter, defaultdict
from typing import Any, Dict, Iterable, List, Optional

try:
    from benchmarks.core import stats as _stats                 # noqa: E402
except Exception:                                               # pragma: no cover
    _stats = None


def _pass_at_k(n: int, c: int, k: int) -> float:
    if _stats is not None:
        try:
            return float(_stats.pass_at_k(n, c, k))
        except Exception:
            pass
    if n <= 0 or c <= 0:
        return 0.0
    if n - c < k:
        return 1.0
    prob = 1.0
    for i in range(k):
        prob *= (n - c - i) / (n - i)
    return round(max(0.0, min(1.0, 1.0 - prob)), 4)


def summarize(records: Iterable[Dict[str, Any]]) -> Dict[str, Any]:
    """Aggregate benchmark run records without dropping any failure."""
    recs = [r for r in (records or []) if isinstance(r, dict)]
    total = len(recs)
    passed = sum(1 for r in recs if r.get("passed"))

    by_task: Dict[str, List[int]] = defaultdict(list)
    by_category: Dict[str, Dict[str, float]] = defaultdict(
        lambda: {"total": 0, "passed": 0})
    durations: List[float] = []
    costs: List[float] = []
    ttfts: List[float] = []
    failures: Counter = Counter()
    cheats: Counter = Counter()

    for rec in recs:
        ok = 1 if rec.get("passed") else 0
        by_task[str(rec.get("task_id", "") or "unknown")].append(ok)
        cat = str(rec.get("category", "") or "uncategorized")
        by_category[cat]["total"] += 1
        by_category[cat]["passed"] += ok
        durations.append(float(rec.get("duration_s") or 0.0))
        costs.append(float(rec.get("cost_usd") or 0.0))
        if rec.get("ttft_s") is not None:
            ttfts.append(float(rec.get("ttft_s") or 0.0))
        if not ok:
            failures[str(rec.get("failure_reason") or "unknown")[:240]] += 1
        for flag in (rec.get("cheat_flags") or []):
            cheats[str(flag)] += 1

    pass_at_k: Dict[str, float] = {}
    if by_task:
        for k in (1, 2, 3):
            vals = [_pass_at_k(len(scores), sum(scores), k)
                    for scores in by_task.values()]
            pass_at_k[f"k{k}"] = round(sum(vals) / len(vals), 4)

    summary = {
        "total": total,
        "passed": passed,
        "failed": total - passed,
        "pass_rate": round(passed / total, 4) if total else 0.0,
        "pass_at_k": pass_at_k,
        "by_category": {
            cat: {
                "total": int(data["total"]),
                "passed": int(data["passed"]),
                "pass_rate": round(data["passed"] / data["total"], 4)
                if data["total"] else 0.0,
            }
            for cat, data in sorted(by_category.items())
        },
        "duration_s": {
            "total": round(sum(durations), 3),
            "mean": round(sum(durations) / len(durations), 4)
            if durations else 0.0,
            "max": round(max(durations), 4) if durations else 0.0,
        },
        "cost_usd": round(sum(costs), 6),
        "ttft_s": {
            "observed": len(ttfts),
            "mean": round(sum(ttfts) / len(ttfts), 4) if ttfts else None,
        },
        "failure_reasons": dict(failures.most_common()),
        "cheat_flags": dict(cheats.most_common()),
    }
    return summary


def run_eval(agents: str = "fixture-perfect,slacker-baseline",
             categories: str = "",
             tasks: str = "",
             repeats: int = 1,
             sandbox: str = "auto",
             allow_llm: bool = False,
             report_path: str = "") -> Dict[str, Any]:
    """Run the existing suite and return a reliability report.

    Safety: AI adapters are skipped unless ``allow_llm`` is explicitly True.
    A skip is recorded in the report, never silently hidden.
    """
    from benchmarks.core import adapters, runner                # noqa: WPS433

    wanted = [n.strip() for n in agents.split(",") if n.strip()]
    skipped: List[str] = []
    kept: List[str] = []
    for name in wanted:
        cls = adapters.ADAPTERS.get(name)
        if cls is not None and cls.kind == "ai" and not allow_llm:
            skipped.append(name)
        else:
            kept.append(name)

    if not kept:
        return {
            "mode": "blocked",
            "reason": "no agent allowed (AI adapters need --allow-llm)",
            "requested_agents": wanted,
            "skipped_agents": skipped,
            "summary": summarize([]),
        }

    ns = argparse.Namespace(
        agents=",".join(kept),
        categories=categories,
        tasks=tasks,
        repeats=int(repeats),
        sandbox=sandbox,
        keep_ws=False,
        run_id="",
    )
    records = runner.run_suite(ns) or []
    report = {
        "mode": "local",
        "engine": "benchmarks.core.runner.run_suite",
        "agents": kept,
        "skipped_agents": skipped,
        "categories": categories,
        "tasks": tasks,
        "repeats": int(repeats),
        "sandbox": sandbox,
        "allow_llm": bool(allow_llm),
        "summary": summarize(records),
        "records": records,
    }
    if report_path:
        report["report_path"] = write_report(report, report_path)
    return report


def write_report(report: Dict[str, Any], path: str) -> str:
    target = os.path.abspath(path)
    os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
    with open(target, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
    return target


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="eval-harness")
    sub = ap.add_subparsers(dest="cmd")

    run = sub.add_parser("run", help="run benchmark suite via wrapper")
    run.add_argument("--agents", default="fixture-perfect,slacker-baseline")
    run.add_argument("--categories", default="")
    run.add_argument("--tasks", default="")
    run.add_argument("--repeats", type=int, default=1)
    run.add_argument("--sandbox", default="auto")
    run.add_argument("--allow-llm", action="store_true",
                     help="EXPLICIT approval gate; data may leave device")
    run.add_argument("--report", default="")

    summ = sub.add_parser("summary", help="summarize recorded runs.jsonl")
    summ.add_argument("--runs", default="benchmarks/runs/runs.jsonl")
    summ.add_argument("--report", default="")

    args = ap.parse_args(argv)
    if args.cmd == "run":
        report = run_eval(args.agents, args.categories, args.tasks,
                          args.repeats, args.sandbox, args.allow_llm,
                          args.report)
        print(json.dumps({
            "mode": report["mode"],
            "summary": report["summary"],
            "skipped_agents": report.get("skipped_agents", []),
        }, ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "summary":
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
        report = {"source": args.runs, "summary": summarize(records)}
        print(json.dumps(report, ensure_ascii=False, indent=2))
        if args.report:
            print("REPORT:", write_report(report, args.report))
        return 0
    ap.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
