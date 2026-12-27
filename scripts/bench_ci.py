"""Continuous benchmarking gate — run after every agent change (AGENTS.md #11).

Reads the current season's runs from `benchmarks/runs/runs.jsonl` and:
  * checks engine sanity (fixture-perfect 100%, slacker 0%)
  * compares per-agent/category pass rate with the saved baseline
  * flags any drop >= --drop-pp (default 5 percentage points)
  * writes `benchmarks/runs/ci_report.json` (append-only history in ci_history.jsonl)

Exit code 1 on any alert, 0 when clean.  `--save-baseline` records the current
scores as the new baseline (use only after a verified, accepted run).

    python scripts/bench_ci.py
    python scripts/bench_ci.py --save-baseline
    python scripts/bench_ci.py --season core216-2026-12-05 --drop-pp 0.03
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from benchmarks.core import ci, schema, trace  # noqa: E402

RUNS_DIR = ROOT / "benchmarks" / "runs"
BASELINE = RUNS_DIR / "bench_baseline.json"
REPORT = RUNS_DIR / "ci_report.json"
HISTORY = RUNS_DIR / "ci_history.jsonl"


def main() -> int:
    ap = argparse.ArgumentParser(prog="bench-ci")
    ap.add_argument("--season", default="auto",
                    help="'auto' = sealed task_library season, '' = all runs")
    ap.add_argument("--drop-pp", type=float, default=ci.DEFAULT_DROP_PP)
    ap.add_argument("--baseline", default=str(BASELINE))
    ap.add_argument("--save-baseline", action="store_true")
    ap.add_argument("--json", default=str(REPORT))
    args = ap.parse_args()

    if args.season == "auto":
        lib = schema.load_json(schema.TASK_LIBRARY, {}) or {}
        season = lib.get("season", "")
    else:
        season = args.season

    runs = trace.load_runs()
    if args.save_baseline:
        current = ci.scores_from_runs(ci.filter_runs(runs, season))
        if not current:
            print("no runs for season %r — baseline not saved" % (season or "all"))
            return 2
        payload = ci.save_baseline(args.baseline, current, season)
        print("baseline saved: %s (%d agents, season=%s)" % (
            args.baseline, len(payload["scores"]), season or "all"))
        return 0

    baseline = ci.load_baseline(args.baseline)
    result = ci.evaluate(runs, baseline, season, args.drop_pp)
    result["generated"] = time.strftime("%Y-%m-%d %H:%M:%S")
    out = Path(args.json)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(HISTORY, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"ts": result["generated"], "season": season,
                             "ok": result["ok"], "runs": result["runs"],
                             "alerts": len(result["alerts"])},
                            ensure_ascii=False) + "\n")

    print("BENCH CI: %s · season=%s · runs=%d · agents=%s%s" % (
        "GREEN" if result["ok"] else "RED", season or "all",
        result["runs"], ",".join(result["agents"]) or "-",
        "" if baseline else " · no baseline (sanity only)"))
    for alert in result["alerts"]:
        print("  [%s] %s / %s: %s" % (
            alert["severity"], alert["agent"], alert.get("category", "ALL"),
            alert["detail"]))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
