"""Continuous benchmarking — CI regression gate (AGENTS.md #11).

Bina stat ke winner nahi; bina baseline ke "regression" bhi nahi.  Yeh module
sirf shot-term truth deta hai:

  * current season ke runs se per-agent/per-category pass_rate + mean nikalta hai
  * pichhle baseline se compare karke drop >= drop_pp (default 5pp) par
    `regression` alert deta hai
  * engine sanity hard gate: `fixture-perfect` 100% pass, `slacker-baseline` 0%
    pass — warna grader/task bug hai, agent regression nahi
  * season filter: purane season ke runs mix nahi hote

Pure functions (no I/O except explicit save/load helpers) so tests are
deterministic and offline.
"""
from __future__ import annotations

import json
import os
import time

DEFAULT_DROP_PP = 0.05
SANITY_PERFECT = "fixture-perfect"
SANITY_SLACKER = "slacker-baseline"


def scores_from_runs(runs):
    """Aggregate raw run records -> {agent: {category|ALL: {mean, pass_rate, runs}}}."""
    buckets = {}
    for r in runs or []:
        agent = str(r.get("agent") or "?")
        cat = str(r.get("category") or "?")
        row = buckets.setdefault(agent, {})
        score = float(r.get("score") or 0.0)
        passed = bool(r.get("passed"))
        for key in (cat, "ALL"):
            cell = row.setdefault(key, {"scores": [], "passed": 0})
            cell["scores"].append(score)
            cell["passed"] += 1 if passed else 0
    out = {}
    for agent, row in buckets.items():
        out[agent] = {}
        for key, cell in row.items():
            n = len(cell["scores"])
            out[agent][key] = {
                "mean": round(sum(cell["scores"]) / n, 4) if n else 0.0,
                "pass_rate": round(cell["passed"] / n, 4) if n else 0.0,
                "runs": n,
            }
    return out


def scores_from_report(report):
    """Extract the same shape from a leaderboard bench_report.json."""
    out = {}
    for agent, a in ((report or {}).get("agents") or {}).items():
        row = {}
        for cat, pc in (a.get("per_category") or {}).items():
            row[cat] = {
                "mean": float(pc.get("mean") or 0.0),
                "pass_rate": float(pc.get("pass_rate") or 0.0),
                "runs": int(pc.get("runs") or 0),
            }
        out[agent] = row
    return out


def filter_runs(runs, season=""):
    """Only runs stamped with this season (unstamped legacy runs excluded)."""
    if not season:
        return list(runs or [])
    want = str(season)
    return [r for r in (runs or []) if str(r.get("season") or "") == want]


def compare(baseline, current, drop_pp=DEFAULT_DROP_PP):
    """Per agent/category pass_rate drop >= drop_pp -> regression alert."""
    alerts = []
    for agent, cats in sorted((current or {}).items()):
        for cat, cur in sorted(cats.items()):
            base = (baseline.get(agent) or {}).get(cat)
            if not base or not base.get("runs"):
                continue
            delta = round(float(cur["pass_rate"]) - float(base["pass_rate"]), 4)
            if delta <= -abs(float(drop_pp)):
                alerts.append({
                    "severity": "regression",
                    "agent": agent,
                    "category": cat,
                    "baseline_pass_rate": base["pass_rate"],
                    "current_pass_rate": cur["pass_rate"],
                    "delta_pp": round(delta * 100, 2),
                    "detail": "pass rate dropped %+.2fpp vs baseline" % (delta * 100),
                })
    return alerts


def sanity_alerts(current):
    """Hard engine gate: perfect fixture must pass all; slacker must pass none."""
    alerts = []
    perf = (current or {}).get(SANITY_PERFECT)
    if perf:
        allc = perf.get("ALL") or {}
        pr = float(allc.get("pass_rate", 1.0))
        if pr < 1.0:
            alerts.append({
                "severity": "engine-bug", "agent": SANITY_PERFECT,
                "pass_rate": pr,
                "detail": "fixture-perfect must pass 100%% (got %.1f%%)" % (pr * 100),
            })
    slack = (current or {}).get(SANITY_SLACKER)
    if slack:
        allc = slack.get("ALL") or {}
        pr = float(allc.get("pass_rate", 0.0))
        if pr > 0.0:
            alerts.append({
                "severity": "engine-bug", "agent": SANITY_SLACKER,
                "pass_rate": pr,
                "detail": "slacker-baseline must pass 0%% (got %.1f%%) — grader/task bug"
                          % (pr * 100),
            })
    return alerts


def evaluate(runs, baseline=None, season="", drop_pp=DEFAULT_DROP_PP):
    """Full gate result for the given runs (filtered to `season`)."""
    filtered = filter_runs(runs, season)
    current = scores_from_runs(filtered)
    alerts = sanity_alerts(current)
    if baseline:
        alerts.extend(compare(baseline, current, drop_pp))
    return {
        "ok": not alerts,
        "season": season,
        "runs": len(filtered),
        "agents": sorted(current),
        "scores": current,
        "alerts": alerts,
        "baseline_used": bool(baseline),
    }


def load_baseline(path):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return data.get("scores") or {}
    except Exception:
        return {}


def save_baseline(path, current, season=""):
    payload = {"season": season, "ts": time.strftime("%Y-%m-%d %H:%M:%S"),
               "scores": current}
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=1)
    os.replace(tmp, path)
    return payload
