"""Runner — Task Library -> Sandbox -> Agent Adapter -> Trace -> Grader
-> runs.jsonl (queryable). CLI: run | status | replay.

HAR RUN: fresh isolated workspace (Windows-jail / Docker), setup files
wipe-then-write, agent solve, grader deterministic, trace events
(task/reply/files/grade), record append-only, workspace wiped after.

FAIRNESS CONTRACT: same task + same budgets + same hidden-test flow per
agent; repeats deterministic. LLM agents gated by OKTIMAS_ALLOW_LLM=1
(Hassan approval — data-leaving-device honesty). Hidden test content
NEVER recorded in trace (only file sizes + grade summary).
"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__)))))

from benchmarks.core import schema                       # noqa: E402
from benchmarks.core import trace                        # noqa: E402
from benchmarks.core.sandbox import select_sandbox       # noqa: E402
from benchmarks.core.adapters import (                   # noqa: E402
    SolveResult, get_adapter, ADAPTERS, EST_USD_PER_1K_TOKENS)
from benchmarks.core.graders import run_grader, GRADER_VERSION  # noqa: E402
from benchmarks.task_library import (                    # noqa: E402
    discover_private_tasks, discover_tasks)


def run_one(task, adapter, repeat, sb, sb_name, keep_ws=False, season=""):
    t0 = time.time()
    stamp = time.strftime("%Y-%m-%d %H:%M:%S")
    run_id = schema.new_run_id(adapter.name, task["id"], repeat, stamp)
    ws = sb.workspace(task["id"], run_id)
    sb.setup(task, ws)
    trace.record_event(run_id, 0, "task", {
        "task_id": task["id"], "category": task["category"],
        "difficulty": task.get("difficulty", ""), "sandbox": sb_name,
        "instructions": str(task.get("instructions", ""))[:300]})
    try:
        res = adapter.solve(task)
    except Exception as e:                       # noqa: BLE001
        res = SolveResult(message=f"adapter-crash: {str(e)[:200]}")
    gr = run_grader(task, res, ws, sb)

    rec = schema.empty_run_record(
        run_id=run_id, task_id=task["id"], agent=adapter.name,
        repeat=int(repeat), category=task["category"],
        difficulty=task.get("difficulty", ""),
        status="passed" if gr.passed else "failed",
        started=stamp, duration_s=round(time.time() - t0, 3),
        ttft_s=res.ttft_s,
        tokens_in=int(getattr(res, "tokens_in", 0) or 0),
        tokens_out=int(getattr(res, "tokens_out", 0) or 0),
        cost_usd=round((int(getattr(res, "tokens_in", 0) or 0) +
                        int(getattr(res, "tokens_out", 0) or 0)) / 1000.0 *
                       EST_USD_PER_1K_TOKENS, 6),
        passed=gr.passed, score=gr.score,
        failure_reason="; ".join(gr.reasons)[:240],
        cheat_flags=list(gr.cheats),
        steps=len(getattr(res, "steps", []) or []),
        task_hash=task.get("hash", ""), grader=task.get("grader", ""),
        season=season, grader_version=GRADER_VERSION)
    trace.record_run(rec)
    trace.record_event(run_id, 1, "reply",
                       {"text": str(res.message)[:400]})
    trace.record_event(run_id, 2, "files", {
        "files": {str(k)[:120]: len(str(v))
                  for k, v in (res.files or {}).items()}})
    trace.record_event(run_id, 3, "grade",
                       dict(gr.as_dict(), grader_version=GRADER_VERSION))
    if hasattr(sb, "wipe_path"):
        sb.wipe_path(ws)
    return rec


def run_suite(args):
    sb, sb_name = select_sandbox(args.sandbox)
    suite = getattr(args, "suite", "public")
    if suite == "private":
        tasks = discover_private_tasks()
        season = "private-heldout-2026-12-03"
    else:
        tasks = discover_tasks()
        season = (schema.load_json(schema.TASK_LIBRARY, {}) or {}).get("season", "")
    if args.categories:
        want = {c.strip().lower()
                for c in args.categories.split(",") if c.strip()}
        tasks = [t for t in tasks if t["category"] in want]
    if args.tasks:
        ids = {s.strip() for s in args.tasks.split(",") if s.strip()}
        tasks = [t for t in tasks if t["id"] in ids]
    recs = []
    for name in [a.strip() for a in args.agents.split(",") if a.strip()]:
        cls = ADAPTERS.get(name)
        if not cls:
            print(f"unknown agent '{name}' — available: {sorted(ADAPTERS)}")
            continue
        if cls.kind == "ai" and os.environ.get("OKTIMAS_ALLOW_LLM") != "1":
            print(f"SKIP {name}: LLM runs need OKTIMAS_ALLOW_LLM=1 "
                  "(Hassan approval gate — honest data-leave-device rule)")
            continue
        ad = get_adapter(name)
        print(f"AGENT {name} | sandbox={sb_name} | tasks={len(tasks)} "
              f"repeats={args.repeats}")
        for t in tasks:
            for r in range(1, args.repeats + 1):
                rec = run_one(t, ad, r, sb, sb_name, args.keep_ws, season=season)
                recs.append(rec)
                if not rec["passed"]:
                    print(f"  FAIL {t['id']} r{r} :: "
                          f"{rec['failure_reason'][:100]}")
        passed = sum(1 for x in recs if x["agent"] == name and x["passed"])
        total = sum(1 for x in recs if x["agent"] == name)
        print(f"  -> {name}: {passed}/{total} passed")
    try:
        from benchmarks.core.leaderboard import recompute
        rep = recompute()
        print(f"REPORT updated: runs={rep['total_runs']} "
              f"agents={sorted(rep['agents'])}")
    except Exception as e:                       # noqa: BLE001
        print("leaderboard skip:", str(e)[:200])
    return recs


def force_wipe_workdir():
    from benchmarks.core.sandbox import WindowsJail
    WindowsJail().wipe()


def main():
    ap = argparse.ArgumentParser(prog="bench-runner")
    ap.add_argument("cmd", nargs="?", default="run",
                    choices=["run", "status", "replay", "wipe"])
    ap.add_argument("--agents", default="fixture-perfect,slacker-baseline")
    ap.add_argument("--categories", default="")
    ap.add_argument("--tasks", default="")
    ap.add_argument("--repeats", type=int, default=1)
    ap.add_argument("--sandbox", default="auto")
    ap.add_argument("--suite", default="public", choices=["public", "private"])
    ap.add_argument("--keep-ws", action="store_true")
    ap.add_argument("--run-id", default="")
    a = ap.parse_args()

    if a.cmd == "run":
        run_suite(a)
    elif a.cmd == "status":
        runs = trace.load_runs()
        print(f"total recorded runs: {len(runs)}")
        for r in runs[-12:]:
            print(f"  {r['run_id'][:44]} {r['status']:<6} "
                  f"score={r['score']} {r['duration_s']}s")
    elif a.cmd == "replay":
        if not a.run_id:
            print("replay needs --run-id")
            sys.exit(2)
        print(trace.replay(a.run_id))
    elif a.cmd == "wipe":
        force_wipe_workdir()
        print("workspace wiped")


if __name__ == "__main__":
    main()
