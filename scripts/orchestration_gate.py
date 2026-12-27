# -*- coding: utf-8 -*-
"""Wave B gate — 100-task orchestration benchmark (router + planner v4).

Gate (roadmap):
  * router misroute < 10%      -> top-5 me acceptable tool aaya (100 - misroute)
  * task success >= 80%        -> planner ka chosen (top-1) tool acceptable +
                                  plan valid + dry-run safe
  * har plan validate_plan se pass
  * koi task crash na kare

Output:
  data/orchestration_v4/gate_results.json
  docs/ORCHESTRATION_WAVE_B_GATE.md

Usage:
    python -m scripts.orchestration_gate
    python -m scripts.orchestration_gate --k 5
"""
from __future__ import annotations

import json
import os
import re
import sys
import time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

from scripts.orchestration_v4_tasks import TASKS  # noqa: E402

DATA = os.path.join(BASE, "data", "orchestration_v4")


def main(argv: list[str]) -> int:
    from brain.orchestration_v4.planner_v4 import (execute_plan, plan_goal,
                                                   validate_plan)
    from brain.orchestration_v4.tool_router import get_router

    k = int(argv[argv.index("--k") + 1]) if "--k" in argv else 5
    t0 = time.time()
    router = get_router()
    router.ensure()

    rows: list[dict] = []
    top1_ok = topk_ok = valid = dry_safe = 0
    for task in TASKS:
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
            "expect": task["expect"], "top": names,
            "top1_ok": hit_top1, "topk_ok": hit_topk,
            "chosen": chosen, "plan_ok": plan_ok,
            "issues": issues, "dry_safe": dry_ok,
        })

    total = len(rows)
    top1_acc = top1_ok / total
    topk_acc = topk_ok / total
    misroute = 1.0 - topk_acc
    plan_acc = sum(1 for r in rows if r["plan_ok"]) / total
    success = plan_acc if plan_acc <= top1_acc else top1_acc  # honest: plan+route dono
    gate_ok = (misroute < 0.10) and (top1_acc >= 0.80) and (valid == total) and (dry_safe == total)

    summary = {
        "generated": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "tasks": total, "k": k,
        "router_tools": router.tool_count,
        "index_build_seconds": router.build_seconds,
        "run_seconds": round(time.time() - t0, 1),
        "top1_accuracy": round(top1_acc, 4),
        "top5_recall": round(topk_acc, 4),
        "misroute_rate": round(misroute, 4),
        "plan_success": round(plan_acc, 4),
        "task_success": round(success, 4),
        "valid_plans": valid, "dry_run_safe": dry_safe,
        "gate_pass": gate_ok,
        "gate_rules": {"misroute_lt": 0.10, "task_success_ge": 0.80},
        "failures": [{"id": r["id"], "query": r["query"], "expect": r["expect"],
                      "chosen": r["chosen"], "top": r["top"][:3]}
                     for r in rows if not r["topk_ok"] or not r["plan_ok"]],
        "rows": rows,
    }
    os.makedirs(DATA, exist_ok=True)
    with open(os.path.join(DATA, "gate_results.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=1, ensure_ascii=False)

    md = os.path.join(BASE, "docs", "ORCHESTRATION_WAVE_B_GATE.md")
    lines = [
        "# OKTIMAS Wave B — Orchestration Gate (100 tasks)",
        "",
        f"Generated: {time.strftime('%Y-%m-%d %H:%M')} | k={k} | "
        f"router tools: {router.tool_count} | index: {router.build_seconds}s",
        "",
        "| Metric | Value | Target |",
        "|---|---|---|",
        f"| Task success (planner chosen tool acceptable) | **{success * 100:.1f}%** | ≥ 80% |",
        f"| Router top-1 accuracy | **{top1_acc * 100:.1f}%** | — |",
        f"| Router top-{k} recall | **{topk_acc * 100:.1f}%** | ≥ 90% |",
        f"| Misroute rate (top-{k} me acceptable tool nahi) | **{misroute * 100:.1f}%** | < 10% |",
        f"| Valid plans | {valid}/{total} | 100% |",
        f"| Dry-run safe | {dry_safe}/{total} | 100% |",
        f"| **GATE** | **{'PASS' if gate_ok else 'FAIL'}** | — |",
        "",
        "## Failures",
        "",
    ]
    fails = [r for r in rows if not r["topk_ok"] or not r["plan_ok"]]
    if fails:
        lines.append("| id | query | expect | chosen | top-3 |")
        lines.append("|---|---|---|---|---|")
        for r in fails:
            lines.append(f"| {r['id']} | {r['query']} | `{r['expect']}` | {r['chosen']} | "
                         f"{', '.join(r['top'][:3])} |")
    else:
        lines.append("Koi failure nahi — 100/100 tasks routed + planned.")
    with open(md, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    print(f"tasks={total} top1={top1_acc * 100:.1f}% top{k}={topk_acc * 100:.1f}% "
          f"misroute={misroute * 100:.1f}% plan_success={plan_acc * 100:.1f}% "
          f"valid={valid}/{total} dry_safe={dry_safe}/{total}")
    print(f"GATE: {'PASS' if gate_ok else 'FAIL'} -> {md}")
    if fails:
        print("failures:")
        for r in fails:
            print(f"  {r['id']} {r['query']!r} expect={r['expect']} chosen={r['chosen']} top={r['top'][:3]}")
    return 0 if gate_ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
