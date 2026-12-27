"""Leaderboard/Reports — aggregation + statistics + JSON report.

HUKAM (Hassan ka): bina statistical support ke winner declare NAHI.
Verdicts from paired bootstrap p_of_diff; scores/CI from stats engine;
trend history appended per recompute for regression tracking (CI mode
basis). Report JSON: benchmarks/runs/bench_report.json (dashboard
ready), trend: trend.jsonl.
"""
import argparse
import json
import os
import sys
import time
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__)))))

from benchmarks.core import schema                        # noqa: E402
from benchmarks.core import trace                        # noqa: E402
from benchmarks.core.graders import infer_grader_version  # noqa: E402
from benchmarks.core.stats import (SEED, mean, bootstrap_ci,    # noqa: E402
                                   flaky_tasks, pass_at_k, p_of_diff,
                                   std)

LIMITATIONS = [
    "windows-jail sandbox: true OS-level network block nahi hai — tasks "
    "offline design hain; docker adapter available ho to zyada sakht.",
    "oktimas LLM agent approval-gated (OKTIMAS_ALLOW_LLM=1) — abhi "
    "fixture/slacker sanity baselines hi recorded hain.",
    "Stage-2 graders implemented: deterministic rubric + calibrated LLM judge "
    "(different judge model, agreement>=0.8, OKTIMAS_ALLOW_LLM=1 gate); core216 "
    "tasks use deterministic graders only so far.",
    "Research partial-credit (0.7) digits-only heuristic hai.",
]


def _buckets(runs):
    by_agent = {}
    for r in runs:
        a = by_agent.setdefault(r.get("agent", "?"), {
            "scores": defaultdict(list), "by_task": defaultdict(list),
            "versions": defaultdict(list),
            "passed": defaultdict(int), "n": defaultdict(int),
            "times": [], "ttfts": [], "costs": [], "cheats": 0,
            "fails": [], "runs": 0})
        sc = float(r.get("score") or 0.0)
        cat = r.get("category", "?") or "?"
        a["scores"][cat].append(sc)
        a["scores"]["ALL"].append(sc)
        a["by_task"][r.get("task_id", "?")].append(sc)
        # grader version (stamp naya hai — unstamped par date-backfill
        # inference: pre-2026-12-06 runs v1 hints se grade hue the) —
        # version-skew detection ke liye (AGENTS.md #4 reproducibility)
        a["versions"][r.get("task_id", "?")].append(
            infer_grader_version(r))
        a["n"][cat] += 1
        a["n"]["ALL"] += 1
        if r.get("passed"):
            a["passed"][cat] += 1
            a["passed"]["ALL"] += 1
        a["times"].append(float(r.get("duration_s") or 0.0))
        if r.get("ttft_s"):
            a["ttfts"].append(float(r["ttft_s"]))
        if r.get("cost_usd"):
            a["costs"].append(float(r["cost_usd"]))
        a["cheats"] += len(r.get("cheat_flags") or [])
        if not r.get("passed"):
            a["fails"].append((r.get("task_id", "?"),
                               (r.get("failure_reason") or "")[:120]))
        a["runs"] += 1
    return by_agent


def _top_reasons(fails):
    tc = Counter(t for t, _ in fails)
    out = []
    for task, cnt in tc.most_common(6):
        sample = next(r for t, r in fails if t == task)
        out.append({"task": task, "count": cnt, "sample_reason": sample})
    return out


def _verdict(a, b, p, d):
    if p is None:
        return "n/a (no common tasks)"
    if p < 0.05:
        return f"{a if d > 0 else b} better (p={p})"
    return "no statistical support"


def _significance(by_agent):
    rows = []
    names = sorted(by_agent)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            pa = by_agent[names[i]]["by_task"]
            pb = by_agent[names[j]]["by_task"]
            p, d = p_of_diff(pa, pb)
            rows.append({"a": names[i], "b": names[j], "p": p,
                         "mean_diff": d,
                         "verdict": _verdict(names[i], names[j], p, d)})
    return rows


def build_report():
    runs = trace.load_runs()
    lib = schema.load_json(schema.TASK_LIBRARY, {}) or {}
    by_agent = _buckets(runs)
    agents = {}
    for name, a in by_agent.items():
        per_cat = {}
        for cat in tuple(schema.CATEGORIES) + ("ALL",):
            sc = a["scores"].get(cat) or []
            if not sc:
                continue
            n, c = a["n"][cat], a["passed"][cat]
            per_cat[cat] = {
                "mean": mean(sc), "ci95": bootstrap_ci(sc),
                "pass_rate": round(c / max(1, n), 4),
                "pass_at_3": pass_at_k(n, c, min(3, n)),
                "runs": n}
        flaky = flaky_tasks(a["by_task"], dict(a["versions"]))
        flaky_only = [f for f in flaky if f["verdict"] == "flaky"]
        skew = [f for f in flaky if f["verdict"] == "version-skew"]
        repeated = [f for f in flaky if f["repeats"] > 1]
        agents[name] = {
            "runs": a["runs"], "per_category": per_cat,
            "avg_time_s": mean(a["times"]),
            "avg_ttft_s": mean(a["ttfts"]),
            "avg_cost_usd": mean(a["costs"]),
            "cheat_flags": a["cheats"],
            "fail_reasons": _top_reasons(a["fails"]),
            # Reliability (AGENTS.md #8: variance across repeated runs):
            "reliability": {
                "score_std": std(a["scores"].get("ALL") or []),
                "tasks_with_repeats": len(repeated),
                "flaky_task_count": len(flaky_only),
                "flaky_tasks": flaky_only[:8],
                # version-skew = grader evolution artifacts, agent flakiness
                # NAHI (HUKAM #12 honest reporting)
                "version_skew_tasks": skew[:8],
                "version_skew_count": len(skew)}}
    return {
        "generated": time.strftime("%Y-%m-%d %H:%M:%S"),
        "season": lib.get("season", "unsealed"),
        "seed": SEED,
        "total_runs": len(runs),
        "agents": agents,
        "significance": _significance(by_agent),
        "limitations": LIMITATIONS,
    }


def _stats_warnings(rep):
    """HUKAM #9: single-run verdicts par honest warning."""
    warns = []
    for name, a in rep["agents"].items():
        rel = a.get("reliability") or {}
        if rel.get("tasks_with_repeats", 0) == 0:
            warns.append(f"{name}: koi task repeated nahi — flakiness "
                         "unknown (single-repeat verdicts provisional)")
        # HUKAM #12 honest: version-skew 'flaky' nahi — grader evolution
        # ka artifact hai (purane false-negative grades naye hints ke
        # bagair grade hue the)
        if rel.get("version_skew_count"):
            tasks = ", ".join(t["task"] for t in rel["version_skew_tasks"])
            warns.append(f"{name}: {rel['version_skew_count']} task(s) "
                         "mixed grader versions se grade hue — 'flaky' "
                         f"nahi, version-skew hai: {tasks}")
    return warns


def recompute():
    rep = build_report()
    rep["stats_warnings"] = _stats_warnings(rep)
    os.makedirs(schema.RUNS_DIR, exist_ok=True)
    with open(schema.REPORT_FILE, "w", encoding="utf-8") as fh:
        json.dump(rep, fh, ensure_ascii=False, indent=1)
    with open(schema.TREND_FILE, "a", encoding="utf-8") as fh:
        snap = {name: (a.get("per_category", {}).get("ALL") or {})
                for name, a in rep["agents"].items()}
        fh.write(json.dumps({"ts": rep["generated"],
                             "season": rep["season"], "agents": snap},
                            ensure_ascii=False) + "\n")
    return rep


def _print_report(rep):
    print(f"SEASON {rep['season']} | runs={rep['total_runs']} | "
          f"seed={rep['seed']}")
    for name, a in sorted(rep["agents"].items()):
        bits = [f"{c}={pc['mean']:.2f}/{pc['pass_rate']:.0%}"
                for c, pc in sorted((a["per_category"] or {}).items())]
        rel = a.get("reliability") or {}
        relbit = ""
        if rel.get("tasks_with_repeats"):
            relbit = (f" | rel: flaky={rel['flaky_task_count']} "
                      f"std={rel['score_std']}")
        print(f" {name:<18} {' '.join(bits) or '(no runs)'} "
              f"| avg_t={a['avg_time_s']}s cost=${a['avg_cost_usd']} "
              f"cheats={a['cheat_flags']}{relbit}")
        for f in (rel.get("flaky_tasks") or [])[:3]:
            print(f"   FLAKY {f['task']}: {f['passes']}/{f['repeats']} pass "
                  f"(std={f['std']})")
        for f in (rel.get("version_skew_tasks") or [])[:3]:
            print(f"   SKEW  {f['task']}: {f['passes']}/{f['repeats']} pass "
                  "(mixed grader versions — flaky nahi)")
    for row in rep["significance"]:
        print(f" SIG {row['a']} vs {row['b']}: {row['verdict']} "
              f"(diff={row['mean_diff']})")
    for name, a in rep["agents"].items():
        if a["fail_reasons"]:
            tr = "; ".join(f"{f['task']}({f['count']})"
                           for f in a["fail_reasons"][:4])
            print(f" FAILS {name}: {tr}")
    for w in rep.get("stats_warnings") or []:
        print(f" WARN {w}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(prog="bench-leaderboard")
    ap.add_argument("cmd", nargs="?", default="print",
                    choices=["print", "rebuild"])
    a = ap.parse_args()
    rep = recompute()
    if a.cmd == "print":
        _print_report(rep)
    else:
        print("bench_report.json + trend.jsonl updated "
              f"(runs={rep['total_runs']})")
