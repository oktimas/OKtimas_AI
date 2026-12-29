# -*- coding: utf-8 -*-
"""Real user-task evaluation (Wave B backlog #2).

Hassan ke ACTUAL kaam (Roman Urdu/English) par planner v4 + router ka
gate chalata hai. Ek JSON file me tasks do:

    [
      {"id": "U001", "cat": "weather", "query": "Karachi ka mausam", "expect": "^weather$"},
      ...
    ]

Usage:
    python scripts/user_task_eval.py --tasks data/my_100_tasks.json
    python scripts/user_task_eval.py --template data/my_100_tasks.json
    python scripts/user_task_eval.py            # built-in 100 tasks par run
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

DATA_DIR = os.path.join(BASE, "data", "user_task_eval")
REPORT_MD = os.path.join(BASE, "docs", "USER_TASK_EVAL.md")


def _load_tasks(path):
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, list):
        raise ValueError("tasks file must be a JSON list")
    out = []
    for i, t in enumerate(data, 1):
        if not isinstance(t, dict):
            raise ValueError(f"task #{i} not an object")
        q = str(t.get("query") or "").strip()
        if not q:
            raise ValueError(f"task #{i} has empty query")
        out.append({
            "id": str(t.get("id") or f"U{i:03d}"),
            "cat": str(t.get("cat") or "user"),
            "query": q,
            "expect": str(t.get("expect") or ".*"),
        })
    return out


def _write_template(path):
    template = [
        {"id": "U001", "cat": "weather", "query": "Karachi ka mausam batao",
         "expect": "^weather$"},
        {"id": "U002", "cat": "file", "query": "mera resume file padho",
         "expect": "^file_read$"},
    ]
    os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(template, fh, indent=2, ensure_ascii=False)
    print(f"Template written: {path}")
    print("Fill it with Hassan's real 100 tasks, then run without --template.")


def evaluate(tasks, k=5):
    from brain.orchestration_v4.planner_v4 import (execute_plan, plan_goal,
                                                   validate_plan)
    from brain.orchestration_v4.tool_router import get_router

    router = get_router()
    router.ensure()
    rows = []
    top1_ok = topk_ok = valid = dry_safe = 0
    t0 = time.time()
    for task in tasks:
        rx = re.compile(task["expect"])
        cands = router.search(task["query"], k=k)
        names = [c["tool"] for c in cands]
        hit_top1 = bool(names and rx.search(names[0]))
        hit_topk = any(rx.search(n) for n in names)
        try:
            plan = plan_goal(task["query"], top_k=k, router=router)
            issues = validate_plan(plan, top_k=k)
            chosen = (plan.get("steps") or [{}])[0].get("tool")
            plan_ok = bool(chosen and rx.search(chosen)) and not issues
            dry = execute_plan(plan, dry_run=True)
            dry_ok = dry.get("status") == "dry_run" and dry.get("executed") == 0
        except Exception as exc:  # noqa: BLE001
            issues = [f"{type(exc).__name__}: {exc}"]
            chosen = None
            plan_ok = dry_ok = False
        top1_ok += hit_top1
        topk_ok += hit_topk
        valid += not issues
        dry_safe += dry_ok
        rows.append({
            "id": task["id"], "cat": task["cat"], "query": task["query"],
            "expect": task["expect"], "top": names, "chosen": chosen,
            "top1_ok": hit_top1, "topk_ok": hit_topk, "plan_ok": plan_ok,
            "issues": issues, "dry_safe": dry_ok,
        })

    total = len(rows) or 1
    top1_acc = top1_ok / total
    topk_acc = topk_ok / total
    misroute = 1.0 - topk_acc
    plan_acc = sum(1 for r in rows if r["plan_ok"]) / total
    success = plan_acc if plan_acc <= top1_acc else top1_acc
    gate_ok = (misroute < 0.10) and (top1_acc >= 0.80) and (valid == len(rows)) and (dry_safe == len(rows))
    return {
        "generated": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "tasks": len(rows), "k": k,
        "router_tools": router.tool_count,
        "run_seconds": round(time.time() - t0, 1),
        "top1_accuracy": round(top1_acc, 4),
        "top5_recall": round(topk_acc, 4),
        "misroute_rate": round(misroute, 4),
        "plan_success": round(plan_acc, 4),
        "task_success": round(success, 4),
        "valid_plans": valid, "dry_run_safe": dry_safe,
        "gate_pass": gate_ok,
        "failures": [{"id": r["id"], "query": r["query"], "expect": r["expect"],
                      "chosen": r["chosen"], "top": r["top"][:3]}
                     for r in rows if not r["topk_ok"] or not r["plan_ok"]],
        "rows": rows,
    }


def _write_report(summary, out_json, out_md):
    os.makedirs(os.path.dirname(os.path.abspath(out_json)) or ".", exist_ok=True)
    with open(out_json, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=1, ensure_ascii=False)
    os.makedirs(os.path.dirname(os.path.abspath(out_md)) or ".", exist_ok=True)
    lines = [
        "# OKTIMAS Real User-Task Evaluation",
        "",
        f"Generated: {summary['generated']} | tasks: {summary['tasks']} | k={summary['k']}",
        "",
        "| Metric | Value | Target |",
        "|---|---|---|",
        f"| Task success | **{summary['task_success'] * 100:.1f}%** | ≥ 80% |",
        f"| Router top-1 | **{summary['top1_accuracy'] * 100:.1f}%** | — |",
        f"| Router top-{summary['k']} recall | **{summary['top5_recall'] * 100:.1f}%** | ≥ 90% |",
        f"| Misroute | **{summary['misroute_rate'] * 100:.1f}%** | < 10% |",
        f"| Valid plans | {summary['valid_plans']}/{summary['tasks']} | 100% |",
        f"| Dry-run safe | {summary['dry_run_safe']}/{summary['tasks']} | 100% |",
        f"| **GATE** | **{'PASS' if summary['gate_pass'] else 'FAIL'}** | — |",
        "",
        "## Failures",
        "",
    ]
    fails = summary["failures"]
    if fails:
        lines.append("| id | query | expect | chosen | top-3 |")
        lines.append("|---|---|---|---|---|")
        for r in fails:
            lines.append(f"| {r['id']} | {r['query']} | `{r['expect']}` | {r['chosen']} | "
                         f"{', '.join(r['top'])} |")
    else:
        lines.append("Koi failure nahi.")
    with open(out_md, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"Report: {out_json}")
    print(f"Report: {out_md}")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", help="JSON file with Hassan's real tasks")
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--template", help="Write a blank template file and exit")
    ap.add_argument("--out-json", default=os.path.join(DATA_DIR, "results.json"))
    ap.add_argument("--out-md", default=REPORT_MD)
    args = ap.parse_args(argv)

    if args.template:
        _write_template(args.template)
        return 0

    if args.tasks:
        tasks = _load_tasks(args.tasks)
    else:
        from scripts.orchestration_v4_tasks import TASKS
        tasks = TASKS

    summary = evaluate(tasks, k=args.k)
    _write_report(summary, args.out_json, args.out_md)
    print(f"tasks={summary['tasks']} top1={summary['top1_accuracy']*100:.1f}% "
          f"top{args.k}={summary['top5_recall']*100:.1f}% "
          f"misroute={summary['misroute_rate']*100:.1f}% "
          f"plan_success={summary['plan_success']*100:.1f}% "
          f"valid={summary['valid_plans']}/{summary['tasks']} "
          f"dry_safe={summary['dry_run_safe']}/{summary['tasks']}")
    print(f"GATE: {'PASS' if summary['gate_pass'] else 'FAIL'}")
    return 0 if summary["gate_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
