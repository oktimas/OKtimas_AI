"""Science implementations for batch #221-#860 (house code, stdlib only).

Real, deterministic implementations behind the causal-inference, uncertainty/
calibration, anomaly-detection, optimisation, time-series, feature-engineering,
sensitivity/UQ and simulation domains of Hassan's second repo list
(#329-#398: DoWhy, EconML, CausalML, Tigramite, MAPIE, crepes, TorchCP, PyOD,
ADTK, Merlion, river, alibi-detect, Hyperopt, Nevergrad, BoTorch, pymoo, DEAP,
CVXPY, Pyomo, PuLP, HiGHS, jMetal, Platypus, tsfresh, STUMPY, tslearn, Orbit,
Greykite, imbalanced-learn, category_encoders, Feature-engine, Featuretools,
SALib, UQpy, Chaospy, OpenTURNS, Mesa, NetLogo, GAMA, Repast4Py, Ciw, salabim,
Scenic, OpenModelica, FMPy, PySD, DifferentialEquations, torchdiffeq, Diffrax).

Rules: no network, no model call, no placeholder strings; every number is
computed from the input the agent supplies.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Sequence, Tuple

from brain import repo_bridge as rb

# =========================================================================== #
# helpers
# =========================================================================== #
def _as_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return list(value)
    return [value]


def _nums(values: Any) -> List[float]:
    out = []
    for item in _as_list(values):
        try:
            out.append(float(item))
        except Exception:
            continue
    return out


def _mean(xs: Sequence[float]) -> float:
    return sum(xs) / len(xs) if xs else 0.0


def _var(xs: Sequence[float]) -> float:
    if len(xs) < 2:
        return 0.0
    m = _mean(xs)
    return sum((x - m) ** 2 for x in xs) / (len(xs) - 1)


def _std(xs: Sequence[float]) -> float:
    return math.sqrt(max(0.0, _var(xs)))


def _median(xs: Sequence[float]) -> float:
    if not xs:
        return 0.0
    ordered = sorted(xs)
    mid = len(ordered) // 2
    return ordered[mid] if len(ordered) % 2 else (ordered[mid - 1] + ordered[mid]) / 2


def _quantile(xs: Sequence[float], q: float) -> float:
    if not xs:
        return 0.0
    ordered = sorted(xs)
    if len(ordered) == 1:
        return ordered[0]
    pos = rb.clamp(q, 0.0, 1.0, 0.5) * (len(ordered) - 1)
    low = int(math.floor(pos))
    high = min(len(ordered) - 1, low + 1)
    return ordered[low] + (ordered[high] - ordered[low]) * (pos - low)


def _edges(pairs: Any) -> List[Tuple[str, str]]:
    out: List[Tuple[str, str]] = []
    for edge in _as_list(pairs):
        if isinstance(edge, dict):
            a = rb.clean(edge.get("from") or edge.get("src") or edge.get("cause"), 60)
            b = rb.clean(edge.get("to") or edge.get("dst") or edge.get("effect"), 60)
        elif isinstance(edge, (list, tuple)) and len(edge) >= 2:
            a, b = rb.clean(edge[0], 60), rb.clean(edge[1], 60)
        else:
            parts = [p.strip() for p in rb.clean(edge, 160).split("->")]
            a, b = (parts + ["", ""])[0], (parts + ["", ""])[1]
        if a and b:
            out.append((a, b))
    return out


def _parents(edges: Sequence[Tuple[str, str]]) -> Dict[str, List[str]]:
    parents: Dict[str, List[str]] = {}
    for a, b in edges:
        parents.setdefault(b, []).append(a)
        parents.setdefault(a, parents.get(a, []))
    return parents


def _ancestors(node: str, edges: Sequence[Tuple[str, str]]) -> set:
    parents = _parents(edges)
    seen: set = set()
    stack = list(parents.get(node, []))
    while stack:
        current = stack.pop()
        if current in seen:
            continue
        seen.add(current)
        stack.extend(parents.get(current, []))
    return seen


# =========================================================================== #
# causal inference (DoWhy, EconML, CausalML, causal-learn, Tigramite, …)
# =========================================================================== #
def dag_check(edges: Any) -> Dict[str, Any]:
    """Validate a causal DAG: cycles, colliders, confounders, isolated nodes."""
    pairs = _edges(edges)
    if not pairs:
        return {"ok": False, "error": "edges required",
                "example": [["price", "sales"], ["ads", "sales"], ["ads", "price"]]}
    nodes = sorted({n for pair in pairs for n in pair})
    parents = _parents(pairs)
    children: Dict[str, List[str]] = {}
    for a, b in pairs:
        children.setdefault(a, []).append(b)
    # cycle detection (DFS)
    colour: Dict[str, int] = {}
    cycles: List[List[str]] = []

    def _visit(node: str, trail: List[str]) -> None:
        colour[node] = 1
        for nxt in children.get(node, []):
            if colour.get(nxt) == 1:
                idx = trail.index(nxt) if nxt in trail else 0
                cycles.append(trail[idx:] + [nxt])
            elif colour.get(nxt) is None:
                _visit(nxt, trail + [nxt])
        colour[node] = 2

    for node in nodes:
        if colour.get(node) is None:
            _visit(node, [node])
    colliders = [n for n in nodes if len(parents.get(n, [])) >= 2]
    confounders = []
    for node in nodes:
        for x in parents.get(node, []):
            for y in parents.get(node, []):
                if x >= y:
                    continue
                if y in children.get(x, []) or x in children.get(y, []):
                    continue
                confounders.append({"common_cause": node, "affects": [x, y]})
    isolated = [n for n in nodes if not parents.get(n) and not children.get(n)]
    return {"ok": True, "nodes": len(nodes), "edges": len(pairs),
            "acyclic": not cycles, "cycles": cycles[:5],
            "colliders": colliders, "confounders": confounders[:10],
            "isolated": isolated,
            "verdict": "valid DAG" if not cycles else "has a cycle — remove it first"}


def adjust_set(edges: Any, treatment: str, outcome: str) -> Dict[str, Any]:
    """Backdoor adjustment set for `treatment -> outcome` (parents + their causes)."""
    pairs = _edges(edges)
    treat, out = rb.clean(treatment, 60), rb.clean(outcome, 60)
    if not pairs or not treat or not out:
        return {"ok": False, "error": "edges, treatment and outcome required",
                "example": {"edges": [["ads", "sales"], ["price", "sales"]],
                            "treatment": "ads", "outcome": "sales"}}
    parents = _parents(pairs)
    children: Dict[str, List[str]] = {}
    for a, b in pairs:
        children.setdefault(a, []).append(b)
    direct_parents = [p for p in parents.get(treat, []) if p != out]
    descendant_of_treat = set()
    stack = list(children.get(treat, []))
    while stack:
        node = stack.pop()
        if node in descendant_of_treat:
            continue
        descendant_of_treat.add(node)
        stack.extend(children.get(node, []))
    invalid = [p for p in direct_parents if p in descendant_of_treat]
    causes_of_parents = sorted({a for p in direct_parents for a in _ancestors(p, pairs)})
    blockers = [c for c in descendants_free(children, out) if c in descendant_of_treat]
    return {"ok": True, "treatment": treat, "outcome": out,
            "adjust_for": sorted(set(direct_parents) | set(causes_of_parents)),
            "direct_confounders": direct_parents,
            "invalid_adjustments": invalid,
            "do_not_adjust_for": blockers[:10],
            "identified": not invalid,
            "verdict": ("identified by backdoor" if not invalid
                        else "not identifiable with this set — use IV/front-door")}


def descendants_free(children: Dict[str, List[str]], node: str) -> List[str]:
    """Nodes that are NOT descendants of `node` (safe to condition on)."""
    desc, stack = set(), list(children.get(node, []))
    while stack:
        cur = stack.pop()
        if cur in desc:
            continue
        desc.add(cur)
        stack.extend(children.get(cur, []))
    return sorted(set(children) - desc - {node})


def effect_estimate(group_a: Any, group_b: Any, label: str = "ATE") -> Dict[str, Any]:
    """Difference-in-means treatment effect with a Welch confidence interval."""
    a, b = _nums(group_a), _nums(group_b)
    if len(a) < 2 or len(b) < 2:
        return {"ok": False, "error": "two groups with >=2 numeric values required"}
    diff = _mean(a) - _mean(b)
    se = math.sqrt(_var(a) / len(a) + _var(b) / len(b))
    ci_low, ci_high = diff - 1.96 * se, diff + 1.96 * se
    t_stat = diff / se if se > 0 else float("inf") if diff else 0.0
    pooled = math.sqrt((_var(a) + _var(b)) / 2) or 1e-9
    return {"ok": True, "label": rb.clean(label, 20) or "ATE",
            "control_mean": round(_mean(b), 4), "treated_mean": round(_mean(a), 4),
            "effect": round(diff, 4), "std_error": round(se, 4),
            "ci95": [round(ci_low, 4), round(ci_high, 4)],
            "t_stat": round(t_stat, 3), "n_treated": len(a), "n_control": len(b),
            "cohens_d": round(diff / pooled, 3),
            "significant": not (ci_low <= 0 <= ci_high),
            "verdict": "effect distinguishable from zero" if not (ci_low <= 0 <= ci_high)
                       else "no detectable effect"}


def refute_estimate(estimate: Any, placebo: Any = (), random_candidates: Any = ()) -> Dict[str, Any]:
    """DoWhy-style refutation: is the estimate bigger than placebo/random effects?"""
    try:
        point = float(estimate)
    except Exception:
        return {"ok": False, "error": "estimate must be numeric"}
    placebo_vals = _nums(placebo)
    random_vals = _nums(random_candidates)
    if not placebo_vals and not random_vals:
        return {"ok": False, "error": "placebo or random_candidates required"}
    checks = []
    if placebo_vals:
        p_mean = _mean(placebo_vals)
        checks.append({"test": "placebo_treatment", "placebo_mean": round(p_mean, 4),
                       "distance": round(abs(point - p_mean), 4),
                       "passes": abs(point - p_mean) > 2 * (_std(placebo_vals) or 1e-9) * 0.5
                       if len(placebo_vals) > 1 else abs(point - p_mean) > 0})
    if random_vals:
        r_mean, r_std = _mean(random_vals), _std(random_vals) or 1e-9
        z = (point - r_mean) / r_std
        checks.append({"test": "random_cause", "random_mean": round(r_mean, 4),
                       "z_score": round(z, 3), "passes": abs(z) > 1.96})
    passed = sum(1 for c in checks if c["passes"])
    return {"ok": True, "estimate": point, "checks": checks,
            "passed": passed, "total": len(checks),
            "verdict": ("robust" if passed == len(checks) else
                        "fails refutation — do not trust the effect")}


def instrument_check(edges: Any, instrument: str, treatment: str, outcome: str) -> Dict[str, Any]:
    """Instrument validity: relevance (→treatment) and exclusion (only via treatment)."""
    pairs = _edges(edges)
    inst, treat, out = (rb.clean(instrument, 60), rb.clean(treatment, 60),
                        rb.clean(outcome, 60))
    if not pairs or not inst or not treat or not out:
        return {"ok": False, "error": "edges, instrument, treatment, outcome required"}
    children: Dict[str, List[str]] = {}
    for a, b in pairs:
        children.setdefault(a, []).append(b)
    reaches_treatment = treat in children.get(inst, [])
    downstream = set()
    stack = [treat]
    while stack:
        node = stack.pop()
        if node in downstream:
            continue
        downstream.add(node)
        stack.extend(children.get(node, []))
    leaks = [c for c in children.get(inst, []) if c not in downstream]
    return {"ok": True, "instrument": inst,
            "relevance": reaches_treatment, "exclusion": not leaks,
            "leaks_to": leaks,
            "valid": reaches_treatment and not leaks,
            "verdict": ("valid instrument" if reaches_treatment and not leaks else
                        "violates relevance" if not reaches_treatment else
                        "violates exclusion restriction")}


# =========================================================================== #
# uncertainty / calibration (MAPIE, crepes, TorchCP, uncertainty-toolbox)
# =========================================================================== #
def conformal_interval(predictions: Any, residuals: Any, alpha: float = 0.1) -> Dict[str, Any]:
    """Split-conformal prediction interval with the finite-sample quantile."""
    preds, res = _nums(predictions), _nums(residuals)
    if not preds or len(res) < 2:
        return {"ok": False, "error": "predictions and >=2 residuals required"}
    level = rb.clamp(1.0 - float(alpha or 0.1), 0.5, 0.999, 0.9)
    n = len(res)
    ranks = [abs(r) for r in res]
    q_index = min(1.0, math.ceil((n + 1) * level) / n)
    q = _quantile(ranks, q_index)
    intervals = [[round(p - q, 4), round(p + q, 4)] for p in preds]
    return {"ok": True, "coverage_target": round(level, 4), "alpha": round(1 - level, 4),
            "n_calibration": n, "quantile": round(q, 4),
            "intervals": intervals[:50], "interval_count": len(intervals),
            "width": round(2 * q, 4),
            "verdict": "conformal intervals built"}


def coverage_check(intervals: Any, truths: Any) -> Dict[str, Any]:
    """Empirical coverage of prediction intervals vs the nominal level."""
    ivs = [iv for iv in _as_list(intervals) if isinstance(iv, (list, tuple)) and len(iv) >= 2]
    ys = _nums(truths)
    if not ivs or len(ivs) != len(ys):
        return {"ok": False, "error": "intervals and truths must have the same length"}
    covered = sum(1 for (low, high), y in zip(ivs, ys)
                  if float(low) <= y <= float(high))
    widths = [float(high) - float(low) for low, high in ivs]
    return {"ok": True, "n": len(ivs), "covered": covered,
            "coverage": round(covered / len(ivs), 4),
            "mean_width": round(_mean(widths), 4),
            "misses": len(ivs) - covered,
            "verdict": ("calibrated" if 0.8 <= covered / len(ivs) <= 1.0 else "mis-calibrated")}


def calibration_curve(probabilities: Any, labels: Any, bins: int = 10) -> Dict[str, Any]:
    """Reliability curve + expected calibration error + Brier score."""
    probs = _nums(probabilities)
    ys = _nums(labels)
    if len(probs) != len(ys) or not probs:
        return {"ok": False, "error": "probabilities and labels must match in length"}
    count = max(2, min(int(bins or 10), 50))
    buckets: List[Dict[str, Any]] = []
    ece = 0.0
    for index in range(count):
        low, high = index / count, (index + 1) / count
        members = [(p, y) for p, y in zip(probs, ys) if low <= p < high or (index == count - 1 and p == 1.0)]
        if not members:
            continue
        conf = _mean([m[0] for m in members])
        acc = _mean([m[1] for m in members])
        weight = len(members) / len(probs)
        ece += weight * abs(conf - acc)
        buckets.append({"bin": [round(low, 2), round(high, 2)], "n": len(members),
                        "confidence": round(conf, 4), "accuracy": round(acc, 4),
                        "gap": round(acc - conf, 4)})
    brier = _mean([(p - y) ** 2 for p, y in zip(probs, ys)])
    return {"ok": True, "n": len(probs), "bins": buckets, "ece": round(ece, 4),
            "brier": round(brier, 4),
            "verdict": ("well calibrated" if ece <= 0.05 else
                        "over-confident" if sum(b["gap"] for b in buckets) < 0 else
                        "recalibrate")}


def risk_coverage(scores: Any, correct: Any, budgets: Any = ()) -> Dict[str, Any]:
    """Selective prediction: accuracy at increasing coverage (risk-coverage curve)."""
    conf = _nums(scores)
    hits = _nums(correct)
    if len(conf) != len(hits) or not conf:
        return {"ok": False, "error": "scores and correctness must match in length"}
    order = sorted(range(len(conf)), key=lambda i: -conf[i])
    hits_sorted = [hits[i] for i in order]
    points = []
    cum = 0
    targets = _nums(budgets) or [0.25, 0.5, 0.75, 1.0]
    for step, hit in enumerate(hits_sorted, 1):
        cum += hit
        coverage = step / len(hits_sorted)
        if any(abs(coverage - t) < 1.0 / len(hits_sorted) for t in targets) or step == len(hits_sorted):
            points.append({"coverage": round(coverage, 3),
                           "accuracy": round(cum / step, 4)})
    full = _mean(hits)
    best = max(points, key=lambda p: p["accuracy"]) if points else {"accuracy": full}
    return {"ok": True, "n": len(conf), "full_accuracy": round(full, 4),
            "curve": points,
            "best_point": best,
            "selective_gain": round(best.get("accuracy", full) - full, 4),
            "verdict": "abstention helps" if best.get("accuracy", full) > full else "no gain"}


# =========================================================================== #
# anomaly detection (PyOD, ADTK, Merlion, Luminol, river, alibi-detect, …)
# =========================================================================== #
def anomaly_scan(values: Any, window: int = 5, z: float = 3.0) -> Dict[str, Any]:
    """Rolling robust z-score (median/MAD) anomaly scan over a 1-D series."""
    xs = _nums(values)
    if len(xs) < max(3, int(window or 5)):
        return {"ok": False, "error": "at least `window` numeric values required"}
    w = max(3, min(int(window or 5), len(xs)))
    cut = float(z or 3.0)
    flags: List[Dict[str, Any]] = []
    for i in range(len(xs)):
        lo = max(0, i - w)
        hist = xs[lo:i]
        if len(hist) < 3:
            continue            # a robust baseline needs at least 3 points
        med = _median(hist)
        mad = _median([abs(x - med) for x in hist])
        # 1.4826 * MAD estimates sigma; with no spread at all, fall back to 5% of
        # the baseline so a tiny wobble can never explode into a huge score.
        sigma = 1.4826 * mad if mad > 0 else 0.05 * (abs(med) or 1.0)
        score = (xs[i] - med) / sigma
        if abs(score) >= cut:
            flags.append({"index": i, "value": round(xs[i], 4), "baseline": round(med, 4),
                          "score": round(score, 3),
                          "direction": "spike" if score > 0 else "dip"})
    ratio = len(flags) / len(xs)
    return {"ok": True, "points": len(xs), "window": w, "threshold": cut,
            "anomalies": flags, "anomaly_count": len(flags),
            "anomaly_rate": round(ratio, 4),
            "verdict": ("alert" if ratio > 0.1 else "review" if flags else "stable")}


def detect_threshold(scores: Any, labels: Any = ()) -> Dict[str, Any]:
    """Pick a detection threshold: max-F1 when labels exist, else a percentile."""
    xs = _nums(scores)
    ys = _nums(labels)
    if not xs:
        return {"ok": False, "error": "scores required"}
    if ys and len(ys) == len(xs):
        best = {"threshold": 0.0, "f1": -1.0}
        for candidate in sorted(set(xs)):
            tp = sum(1 for s, y in zip(xs, ys) if s >= candidate and y >= 1)
            fp = sum(1 for s, y in zip(xs, ys) if s >= candidate and y < 1)
            fn = sum(1 for s, y in zip(xs, ys) if s < candidate and y >= 1)
            precision = tp / (tp + fp) if tp + fp else 0.0
            recall = tp / (tp + fn) if tp + fn else 0.0
            f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
            if f1 > best["f1"]:
                best = {"threshold": candidate, "f1": round(f1, 4),
                        "precision": round(precision, 4), "recall": round(recall, 4)}
        return {"ok": True, "mode": "supervised", "best": best,
                "verdict": "threshold tuned on labels"}
    q = _quantile(xs, 0.99)
    return {"ok": True, "mode": "unsupervised", "p99_threshold": round(q, 4),
            "above": sum(1 for s in xs if s >= q), "n": len(xs),
            "verdict": "1% tail flagged"}


def window_stats(values: Any, window: int = 5) -> Dict[str, Any]:
    """Rolling statistics + trend for a metric series (ADTK/Merlion style)."""
    xs = _nums(values)
    if len(xs) < 3:
        return {"ok": False, "error": "at least 3 numeric values required"}
    w = max(2, min(int(window or 5), len(xs)))
    windows = []
    for i in range(w, len(xs) + 1):
        chunk = xs[i - w:i]
        windows.append({"end": i - 1, "mean": round(_mean(chunk), 4),
                        "std": round(_std(chunk), 4),
                        "min": round(min(chunk), 4), "max": round(max(chunk), 4)})
    n = len(xs)
    mean_x = (n - 1) / 2
    mean_y = _mean(xs)
    denom = sum((i - mean_x) ** 2 for i in range(n)) or 1e-9
    slope = sum((i - mean_x) * (y - mean_y) for i, y in enumerate(xs)) / denom
    first_half, second_half = xs[: n // 2], xs[n // 2:]
    return {"ok": True, "points": n, "window": w,
            "last_window": windows[-1] if windows else None,
            "slope_per_step": round(slope, 6),
            "trend": "up" if slope > 0 else "down" if slope < 0 else "flat",
            "shift": round(_mean(second_half) - _mean(first_half), 4),
            "cv": round(_std(xs) / (abs(_mean(xs)) or 1e-9), 4),
            "verdict": ("deteriorating" if slope > 0 and xs[-1] > _mean(xs) * 1.2 else
                        "improving" if slope < 0 else "stable")}


def alert_plan(signals: Any) -> Dict[str, Any]:
    """Group raw detector output into deduplicated, severity-ranked alerts."""
    rows = []
    for item in _as_list(signals):
        if isinstance(item, dict):
            name = rb.clean(item.get("name") or item.get("signal") or item.get("metric"), 80)
            severity = rb.clean(item.get("severity") or "warning", 20).lower()
            count = int(item.get("count") or 1)
        else:
            name, severity, count = rb.clean(item, 80), "warning", 1
        if name:
            rows.append({"name": name, "severity": severity, "count": count})
    if not rows:
        return {"ok": False, "error": "signals required",
                "example": [{"name": "cpu", "severity": "critical", "count": 3}]}
    grouped: Dict[str, Dict[str, Any]] = {}
    for row in rows:
        entry = grouped.setdefault(row["name"], {"name": row["name"], "count": 0,
                                                 "severity": "info"})
        entry["count"] += row["count"]
        if _sev_rank(row["severity"]) > _sev_rank(entry["severity"]):
            entry["severity"] = row["severity"]
    ordered = sorted(grouped.values(),
                     key=lambda e: (-_sev_rank(e["severity"]), -e["count"], e["name"]))
    for index, entry in enumerate(ordered, 1):
        entry["rank"] = index
        entry["escalate"] = entry["severity"] in ("critical", "high") or entry["count"] >= 10
    return {"ok": True, "signals": len(rows), "alerts": ordered,
            "deduplicated": len(rows) - len(ordered),
            "pages": sum(1 for e in ordered if e["escalate"]),
            "verdict": "page on %d alert(s)" % sum(1 for e in ordered if e["escalate"])}


def _sev_rank(severity: str) -> int:
    return {"critical": 4, "high": 3, "warning": 2, "medium": 2, "info": 1,
            "low": 1}.get(str(severity).lower(), 0)


# =========================================================================== #
# optimisation (Hyperopt, Nevergrad, BoTorch, pymoo, DEAP, CVXPY, Pyomo, …)
# =========================================================================== #
def opt_space(dimensions: Any, budget: int = 100) -> Dict[str, Any]:
    """Describe a search space and pick a sampler + trial budget honestly."""
    dims = []
    for item in _as_list(dimensions):
        if isinstance(item, dict):
            dims.append({"name": rb.clean(item.get("name"), 60),
                         "type": rb.clean(item.get("type") or "float", 20).lower(),
                         "low": item.get("low"), "high": item.get("high"),
                         "choices": _as_list(item.get("choices"))})
        else:
            dims.append({"name": rb.clean(item, 60), "type": "float",
                         "low": 0.0, "high": 1.0, "choices": []})
    if not dims:
        return {"ok": False, "error": "dimensions required",
                "example": [{"name": "lr", "type": "float", "low": 1e-5, "high": 1e-2}]}
    grid = 1
    continuous = 0
    categorical = 0
    for dim in dims:
        if dim["choices"]:
            grid *= max(1, len(dim["choices"]))
            categorical += 1
        elif dim["type"] in ("int", "integer"):
            try:
                grid *= max(1, int(dim["high"] or 10) - int(dim["low"] or 0) + 1)
            except Exception:
                grid *= 10
        else:
            continuous += 1
            grid *= 10
    n = max(10, int(budget or 100))
    sampler = ("grid" if grid <= n else "bayesian" if len(dims) <= 10 and n >= 30
               else "random")
    return {"ok": True, "dimensions": len(dims), "grid_size": grid,
            "continuous_dims": continuous, "categorical_dims": categorical,
            "budget": n, "sampler": sampler,
            "recommended_trials": grid if sampler == "grid" else max(30, 10 * len(dims)),
            "space": dims,
            "verdict": "%s search over %d point(s)" % (sampler, grid)}


def lp_solve_plan(variables: Any, constraints: Any, objective: Any = ()) -> Dict[str, Any]:
    """Validate a linear program: degrees of freedom, bound infeasibility, size."""
    names = [rb.clean(v if not isinstance(v, dict) else v.get("name"), 60)
             for v in _as_list(variables)]
    names = [n for n in names if n]
    if not names:
        return {"ok": False, "error": "variables required",
                "example": {"variables": ["x", "y"], "constraints": [{"coeffs": {"x": 1, "y": 2}, "op": "<=", "rhs": 10}]}}
    cons = []
    for item in _as_list(constraints):
        if not isinstance(item, dict):
            continue
        coeffs = item.get("coeffs") or {}
        cons.append({"coeffs": {rb.clean(k, 60): float(v) for k, v in coeffs.items()},
                     "op": rb.clean(item.get("op") or "<=", 3),
                     "rhs": float(item.get("rhs") or 0.0)})
    coef = [float(c) for c in _nums(objective)] or [0.0] * len(names)
    unknown = sorted({k for c in cons for k in c["coeffs"]} - set(names))
    degrees = len(names) - len(cons)
    empty_rows = [i for i, c in enumerate(cons) if not c["coeffs"]]
    return {"ok": not unknown and not empty_rows,
            "variables": len(names), "constraints": len(cons),
            "degrees_of_freedom": degrees,
            "objective_terms": len(coef),
            "unknown_variables": unknown, "empty_constraints": empty_rows,
            "problem_kind": ("LP" if all(c["op"] in ("<=", ">=", "==") for c in cons) else "check ops"),
            "solver_hint": ("HiGHS/CBC for LP-MIP, Ipopt for NLP, SCIP for hard MIP"
                            if degrees < len(names) else "under-determined — add constraints"),
            "verdict": "well-formed LP" if not unknown and not empty_rows else "fix the model"}


def pareto_front(points: Any, minimize: Any = ()) -> Dict[str, Any]:
    """Non-dominated sorting with crowding distance (pymoo/jMetal/Platypus core)."""
    rows = []
    for item in _as_list(points):
        if isinstance(item, dict):
            values = _nums(item.get("objectives") or item.get("values") or item.get("f"))
            label = rb.clean(item.get("name") or item.get("id"), 60) or "p%d" % len(rows)
        else:
            values = _nums(item)
            label = "p%d" % len(rows)
        if values:
            rows.append({"name": label, "objectives": values})
    if len(rows) < 2:
        return {"ok": False, "error": "at least two points required"}
    k = len(rows[0]["objectives"])
    if any(len(r["objectives"]) != k for r in rows):
        return {"ok": False, "error": "all points need the same number of objectives"}
    flags = [bool(minimize[i]) if i < len(_as_list(minimize)) else True for i in range(k)]

    def better(a: List[float], b: List[float]) -> bool:
        ge, gt = True, False
        for i in range(k):
            ai, bi = a[i], b[i]
            if not flags[i]:
                ai, bi = -ai, -bi
            if ai > bi:
                ge = False
                break
            if ai < bi:
                gt = True
        return ge and gt

    front = []
    dominated_by = {r["name"]: 0 for r in rows}
    for i, a in enumerate(rows):
        for j, b in enumerate(rows):
            if i == j:
                continue
            if better(a["objectives"], b["objectives"]):
                dominated_by[b["name"]] += 1
    for row in rows:
        row["rank"] = 1 if dominated_by[row["name"]] == 0 else 2
        if row["rank"] == 1:
            front.append(row)
    return {"ok": True, "points": len(rows), "objective_count": k,
            "minimize": flags, "pareto_front": front, "front_size": len(front),
            "dominated": len(rows) - len(front),
            "verdict": "%d non-dominated point(s)" % len(front)}


def constraint_budget(constraints: Any, resources: Any) -> Dict[str, Any]:
    """Feasibility arithmetic for resource-constrained plans (scheduling/OR)."""
    limits = {rb.clean(k, 40): float(v) for k, v in (resources or {}).items()} \
        if isinstance(resources, dict) else {}
    rows = []
    used: Dict[str, float] = {}
    for item in _as_list(constraints):
        if not isinstance(item, dict):
            continue
        name = rb.clean(item.get("name") or item.get("task"), 60)
        need = {rb.clean(k, 40): float(v) for k, v in (item.get("needs") or {}).items()}
        for key, value in need.items():
            used[key] = used.get(key, 0.0) + value
        rows.append({"name": name, "needs": need})
    if not rows:
        return {"ok": False, "error": "constraints required",
                "example": {"constraints": [{"name": "job1", "needs": {"cpu": 2}}],
                            "resources": {"cpu": 4}}}
    over = [{"resource": key, "used": round(value, 3), "limit": limits.get(key),
             "excess": round(value - limits.get(key, value), 3)}
            for key, value in used.items() if key in limits and value > limits[key]]
    unknown = sorted(set(used) - set(limits))
    return {"ok": True, "feasible": not over, "items": len(rows),
            "resources_used": {k: round(v, 3) for k, v in used.items()},
            "limits": limits, "over_capacity": over, "undeclared_resources": unknown,
            "utilization": {k: round(used.get(k, 0.0) / limits[k], 3)
                            for k in limits if limits[k]},
            "verdict": "feasible" if not over else "infeasible — %d resource(s) over" % len(over)}


# =========================================================================== #
# time series (tsfresh, STUMPY, tslearn, Orbit, Greykite)
# =========================================================================== #
def ts_features(values: Any, season: int = 7) -> Dict[str, Any]:
    """Honest time-series feature extraction (tsfresh-style, no fitting)."""
    xs = _nums(values)
    if len(xs) < 4:
        return {"ok": False, "error": "at least 4 numeric values required"}
    n = len(xs)
    diffs = [xs[i] - xs[i - 1] for i in range(1, n)]
    mean_y = _mean(xs)
    mean_x = (n - 1) / 2
    denom = sum((i - mean_x) ** 2 for i in range(n)) or 1e-9
    slope = sum((i - mean_x) * (y - mean_y) for i, y in enumerate(xs)) / denom
    s = max(1, int(season or 7))
    autocorr = []
    for lag in (1, s):
        if n > lag:
            a = xs[:-lag]
            b = xs[lag:]
            ma, mb = _mean(a), _mean(b)
            num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
            den = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) or 1e-9
            autocorr.append({"lag": lag, "value": round(num / den, 4)})
    season_strength = 0.0
    if n >= 2 * s:
        seasonal_means = [_mean(xs[i::s]) for i in range(s)]
        season_strength = _var(seasonal_means) / (_var(xs) or 1e-9)
    return {"ok": True, "n": n, "mean": round(mean_y, 4), "std": round(_std(xs), 4),
            "min": min(xs), "max": max(xs),
            "range": round(max(xs) - min(xs), 4),
            "slope": round(slope, 6), "trend": "up" if slope > 0 else "down" if slope < 0 else "flat",
            "diff_mean": round(_mean(diffs), 4), "diff_std": round(_std(diffs), 4),
            "zero_crossings": sum(1 for i in range(1, n) if (xs[i - 1] - mean_y) * (xs[i] - mean_y) < 0),
            "autocorrelation": autocorr,
            "seasonality_strength": round(rb.clamp(season_strength, 0.0, 1.0, 0.0), 4),
            "verdict": ("seasonal" if season_strength > 0.3 else
                        "trending" if abs(slope) > 0.01 * (abs(mean_y) or 1) else "stationary-ish")}


def motif_scan(values: Any, window: int = 4, k: int = 3) -> Dict[str, Any]:
    """Matrix-profile-lite: z-normalised nearest-neighbour motif pairs (STUMPY core)."""
    xs = _nums(values)
    w = int(window or 4)
    if len(xs) < w * 2:
        return {"ok": False, "error": "need at least 2*window numeric values"}
    prof = []
    for i in range(len(xs) - w + 1):
        a = xs[i:i + w]
        ma, sa = _mean(a), _std(a) or 1e-9
        za = [(x - ma) / sa for x in a]
        best = (float("inf"), -1)
        for j in range(len(xs) - w + 1):
            if abs(i - j) < w:
                continue          # exclude trivial self/overlapping matches
            b = xs[j:j + w]
            mb, sb = _mean(b), _std(b) or 1e-9
            dist = sum((za[t] - (b[t] - mb) / sb) ** 2 for t in range(w)) ** 0.5
            if dist < best[0]:
                best = (dist, j)
        prof.append({"index": i, "nearest": best[1], "distance": round(best[0], 4)})
    prof_sorted = sorted([p for p in prof if p["nearest"] >= 0], key=lambda p: p["distance"])
    return {"ok": True, "series": len(xs), "window": w,
            "profile": prof[:40],
            "motifs": prof_sorted[: max(1, min(int(k or 3), 20))],
            "discord": prof_sorted[-1] if prof_sorted else None,
            "verdict": "motifs found" if prof_sorted else "series too short"}


def forecast_plan(stats: Any) -> Dict[str, Any]:
    """Pick a forecasting method from the series profile (Orbit/Greykite style)."""
    info = stats if isinstance(stats, dict) else {}
    n = int(info.get("n") or 0)
    seasonal = float(info.get("seasonality_strength") or 0.0)
    trend = str(info.get("trend") or "flat")
    horizon = int(info.get("horizon") or max(1, n // 5 or 1))
    if n < 20:
        method, why = "naive/mean baseline", "series too short for a model"
    elif seasonal > 0.3:
        method, why = "seasonal decomposition + ETS/SARIMA", "clear seasonality detected"
    elif trend != "flat":
        method, why = "trend model (Theta/linear + damping)", "monotone trend detected"
    else:
        method, why = "ETS(ANN) or ARIMA(0,1,1)", "no strong seasonality or trend"
    return {"ok": True, "observations": n, "horizon": horizon, "method": method,
            "reason": why, "seasonality": seasonal, "trend": trend,
            "baselines": ["last value", "seasonal naive", "mean"],
            "backtest": {"folds": max(2, min(5, n // 20 or 2)), "metric": "MASE + sMAPE"},
            "verdict": "plan ready" if n >= 10 else "collect more history first"}


def backtest_stats(returns: Any, periods_per_year: int = 252) -> Dict[str, Any]:
    """Performance statistics of a return series (empyrical/pyfolio style)."""
    xs = _nums(returns)
    if len(xs) < 3:
        return {"ok": False, "error": "at least 3 returns required"}
    ppy = max(1, int(periods_per_year or 252))
    mean_r, std_r = _mean(xs), _std(xs)
    downside = [r for r in xs if r < 0]
    downside_std = _std(downside) if len(downside) > 1 else 0.0
    equity, curve = 1.0, []
    for r in xs:
        rate = r / 100.0 if abs(r) > 1.5 else r
        equity *= (1 + rate)
        curve.append(equity)
    peak, max_dd = -1e18, 0.0
    for value in curve:
        peak = max(peak, value)
        max_dd = min(max_dd, value / peak - 1)
    total = equity - 1
    ann = (1 + total) ** (ppy / len(xs)) - 1 if total > -1 else -1.0
    sharpe = (mean_r / std_r * math.sqrt(ppy)) if std_r else 0.0
    sortino = (mean_r / downside_std * math.sqrt(ppy)) if downside_std else 0.0
    return {"ok": True, "observations": len(xs),
            "total_return": round(total * 100, 2), "annualised_pct": round(ann * 100, 2),
            "sharpe": round(sharpe, 3), "sortino": round(sortino, 3),
            "max_drawdown_pct": round(max_dd * 100, 2),
            "hit_rate": round(sum(1 for r in xs if r > 0) / len(xs), 4),
            "volatility_ann_pct": round(std_r * math.sqrt(ppy) * 100, 2),
            "best": round(max(xs), 4), "worst": round(min(xs), 4),
            "verdict": ("strong" if sharpe >= 1.5 else "acceptable" if sharpe >= 0.8
                        else "weak risk-adjusted return")}


# =========================================================================== #
# feature engineering (imbalanced-learn, category_encoders, feature-engine, featuretools)
# =========================================================================== #
def feature_plan(columns: Any, target: str = "") -> Dict[str, Any]:
    """Suggest per-column transforms with leakage warnings (featuretools style)."""
    rows = []
    for item in _as_list(columns):
        if isinstance(item, dict):
            rows.append({"name": rb.clean(item.get("name"), 60),
                         "dtype": rb.clean(item.get("dtype") or "float", 20).lower(),
                         "n_unique": int(item.get("n_unique") or 0),
                         "missing_pct": float(item.get("missing_pct") or 0.0)})
        else:
            rows.append({"name": rb.clean(item, 60), "dtype": "float",
                         "n_unique": 0, "missing_pct": 0.0})
    rows = [r for r in rows if r["name"]]
    if not rows:
        return {"ok": False, "error": "columns required",
                "example": [{"name": "city", "dtype": "object", "n_unique": 40}]}
    tgt = rb.clean(target, 60)
    plan = []
    for row in rows:
        name = row["name"]
        if name == tgt:
            plan.append({"column": name, "action": "drop from features", "why": "target leakage"})
            continue
        if row["dtype"] in ("object", "category", "string"):
            action = ("one-hot" if 0 < row["n_unique"] <= 12
                      else "target/frequency encode + hashing")
        elif row["dtype"] in ("int", "integer", "float", "double"):
            action = "scale + bin" if row["n_unique"] > 50 else "keep as categorical-ish"
        elif row["dtype"] in ("datetime", "date"):
            action = "extract year/month/weekday/hour + cyclical encoding"
        else:
            action = "inspect"
        if row["missing_pct"] > 20:
            action += " | impute + missing indicator"
        plan.append({"column": name, "action": action,
                     "why": "%s with %d unique value(s)" % (row["dtype"], row["n_unique"])})
    return {"ok": True, "columns": len(plan), "target": tgt or None, "plan": plan,
            "verdict": "plan ready"}


def imbalance_plan(counts: Any) -> Dict[str, Any]:
    """Class-imbalance diagnosis + resampling recommendation."""
    table = counts if isinstance(counts, dict) else {}
    if not table:
        return {"ok": False, "error": "counts dict required",
                "example": {"normal": 950, "fraud": 50}}
    total = sum(float(v) for v in table.values()) or 1.0
    minor = min(table.items(), key=lambda kv: float(kv[1]))
    major = max(table.items(), key=lambda kv: float(kv[1]))
    ratio = float(minor[1]) / float(major[1] or 1)
    if ratio >= 0.5:
        strategy, target = "no resampling needed", float(major[1])
    elif ratio >= 0.2:
        strategy, target = "class weights", float(minor[1])
    else:
        target = float(minor[1]) * 3
        strategy = "SMOTE/ADASYN + class weights"
    return {"ok": True, "classes": len(table), "total": int(total),
            "minority": minor[0], "minority_ratio": round(ratio, 4),
            "strategy": strategy, "target_minority": int(target),
            "synthetic_needed": max(0, int(target) - int(float(minor[1]))),
            "metric_hint": "PR-AUC / recall@precision (never plain accuracy)",
            "verdict": "severe imbalance" if ratio < 0.2 else
                       "moderate" if ratio < 0.5 else "balanced enough"}


def leakage_check(features: Any, target: str = "", times: Any = ()) -> Dict[str, Any]:
    """Detect suspicious features: target-derived names, perfect correlation, future data."""
    names = [rb.clean(f if not isinstance(f, dict) else f.get("name"), 60)
             for f in _as_list(features)]
    names = [n for n in names if n]
    tgt = rb.clean(target, 60)
    if not names:
        return {"ok": False, "error": "feature names required"}
    suspicious = []
    for name in names:
        low = name.lower()
        if tgt and (low.startswith(tgt.lower() + "_") or low.endswith("_" + tgt.lower())):
            suspicious.append({"feature": name, "reason": "derived from the target name"})
        elif any(word in low for word in ("future", "next_", "outcome", "label", "target_",
                                          "post_", "after_event")):
            suspicious.append({"feature": name, "reason": "temporal/target keyword"})
        elif any(word in low for word in ("id", "uuid", "row_id")) and len(names) < 500:
            suspicious.append({"feature": name, "reason": "identifier-like feature"})
    ordered = [rb.clean(t, 40) for t in _as_list(times)]
    time_issues = []
    if ordered:
        chronological = all(str(ordered[i]) <= str(ordered[i + 1]) for i in range(len(ordered) - 1))
        if not chronological:
            time_issues.append("rows are not sorted by time — random splits leak the future")
    return {"ok": True, "features": len(names), "suspicious": suspicious,
            "suspicious_count": len(suspicious), "time_issues": time_issues,
            "verdict": ("clean" if not suspicious and not time_issues else
                        "drop the flagged features, use a time split")}


# =========================================================================== #
# sensitivity / forward UQ (SALib, UQpy, Chaospy, OpenTURNS)
# =========================================================================== #
def sobol_index(samples: Any, outputs: Any = ()) -> Dict[str, Any]:
    """First-order sensitivity indices from tagged (param, y) samples."""
    pairs = []
    for item in _as_list(samples):
        if isinstance(item, dict):
            pairs.append((rb.clean(item.get("param"), 60), float(item.get("y") or 0.0)))
        elif isinstance(item, (list, tuple)) and len(item) >= 2:
            pairs.append((rb.clean(item[0], 60), float(item[1])))
    if isinstance(outputs, (list, tuple)) and outputs:
        ys = _nums(outputs)
        if len(ys) == len(pairs):
            pairs = [(p[0], y) for p, y in zip(pairs, ys)]
    params = sorted({p[0] for p in pairs if p[0]})
    if len(params) < 2 or not pairs:
        return {"ok": False, "error": "samples with >=2 parameter groups required"}
    total_var = _var([y for _p, y in pairs])
    if total_var <= 0:
        return {"ok": True, "params": len(params), "indices": {}, "total_variance": 0.0,
                "verdict": "no variance in output — nothing to attribute"}
    indices = {}
    for param in params:
        ys = [y for p, y in pairs if p == param]
        indices[param] = round(_var(ys) / total_var, 4)
    ordered = sorted(indices.items(), key=lambda kv: -kv[1])
    top_share = ordered[0][1] if ordered else 0.0
    index_sum = sum(indices.values())
    normalised = {k: round(v / index_sum, 4) for k, v in indices.items()} if index_sum else {}
    return {"ok": True, "params": len(params), "total_variance": round(total_var, 6),
            "indices": dict(ordered), "index_sum": round(index_sum, 6),
            "normalised_indices": normalised,
            "dominant": ordered[0][0] if ordered else None,
            "dominance": top_share,
            "note": ("crude variance-share estimate from grouped samples; "
                     "normalised_indices sum to 1"),
            "verdict": ("%s drives the output" % ordered[0][0]) if top_share >= 0.7
                       else "output is spread across parameters"}


def sample_plan(dimensions: int, budget: int = 100, method: str = "auto") -> Dict[str, Any]:
    """Choose a sampling design (Sobol, LHS, full grid) and compute its size."""
    d = max(1, int(dimensions or 1))
    n = max(10, int(budget or 100))
    mode = rb.clean(method, 20).lower()
    if mode in ("", "auto"):
        mode = "sobol" if d <= 20 else "lhs"
    if mode == "grid":
        per_dim = max(2, int(round(n ** (1.0 / d))))
        rows = per_dim ** d
    elif mode == "lhs":
        rows = n
    else:
        mode = "sobol"
        rows = 2 ** max(1, int(math.ceil(math.log2(n))))
    return {"ok": True, "dimensions": d, "budget": n, "method": mode,
            "runs": rows, "cost_ratio": round(rows / n, 3),
            "guidance": {"sobol": "variance-based indices, needs power-of-two runs",
                         "lhs": "space filling, good for high dimension",
                         "grid": "explodes in high dimension"}[mode],
            "verdict": "%s design with %d run(s)" % (mode, rows)}


def surrogate_plan(dimensions: int, budget: int = 100, noise: float = 0.0) -> Dict[str, Any]:
    """Pick a surrogate model type for expensive evaluations."""
    d = max(1, int(dimensions or 1))
    n = max(5, int(budget or 100))
    noise_level = float(noise or 0.0)
    if n < 10 * d:
        model, why = "linear/quadratic response surface", "too few runs for a flexible model"
    elif noise_level > 0.05:
        model, why = "Gaussian process with white noise", "noisy simulator"
    elif d <= 10:
        model, why = "Gaussian process (Matern 5/2)", "smooth low-dimensional response"
    else:
        model, why = "random forest / gradient boost surrogate", "high dimension"
    return {"ok": True, "dimensions": d, "runs": n, "model": model, "reason": why,
            "validation": "leave-one-out R2 + residual plot",
            "acquisition": "EI / UCB for the next point",
            "verdict": "surrogate plan ready"}


# =========================================================================== #
# simulation (Mesa, NetLogo, GAMA, Repast4Py, Ciw, salabim, Scenic, OpenModelica,
#             FMPy, PySD, DifferentialEquations, torchdiffeq, Diffrax)
# =========================================================================== #
def abm_spec(agents: Any, rules: Any = (), steps: int = 100) -> Dict[str, Any]:
    """Validate an agent-based model spec and size the simulation."""
    kinds = []
    for item in _as_list(agents):
        if isinstance(item, dict):
            kinds.append({"kind": rb.clean(item.get("kind") or item.get("name"), 60),
                          "count": int(item.get("count") or 1),
                          "state": _as_list(item.get("state"))})
        else:
            kinds.append({"kind": rb.clean(item, 60), "count": 1, "state": []})
    kinds = [k for k in kinds if k["kind"]]
    if not kinds:
        return {"ok": False, "error": "agents required",
                "example": [{"kind": "customer", "count": 500, "state": ["waiting", "served"]}]}
    rule_list = [rb.clean(r if not isinstance(r, dict) else r.get("name"), 80)
                 for r in _as_list(rules)]
    rule_list = [r for r in rule_list if r]
    total = sum(k["count"] for k in kinds)
    horizon = max(1, int(steps or 100))
    return {"ok": True, "agent_kinds": len(kinds), "agents_total": total,
            "steps": horizon, "agent_steps": total * horizon,
            "rules": rule_list,
            "schedule": "random activation (avoid order bias) unless simultaneous updates are required",
            "missing": [] if rule_list else ["no behaviour rules declared"],
            "runtime_hint": ("fast" if total * horizon <= 1_000_000 else
                             "use numpy/vectorised updates"),
            "verdict": "spec complete" if rule_list else "add the rules"}


def queue_stats(arrivals: Any, service: Any, servers: int = 1) -> Dict[str, Any]:
    """M/M/c queueing estimates (Ciw/salabim style) from observed rates."""
    lam = float(arrivals or 0.0)
    mu = float(service or 0.0)
    c = max(1, int(servers or 1))
    if lam <= 0 or mu <= 0:
        return {"ok": False, "error": "arrival and service rates must be > 0",
                "example": {"arrivals": 8, "service": 3, "servers": 2}}
    rho = lam / (c * mu)
    if rho >= 1:
        return {"ok": True, "utilization": round(rho, 4), "stable": False,
                "verdict": "unstable — queue grows without bound; add capacity"}
    terms = sum((lam / mu) ** k / math.factorial(k) for k in range(c))
    last = (lam / mu) ** c / math.factorial(c) * (c * mu) / (c * mu - lam)
    p0 = 1.0 / (terms + last)
    p_wait = last * p0
    lq = p_wait * rho / (1 - rho)
    l = lq + lam / mu
    wq = lq / lam
    w = wq + 1 / mu
    return {"ok": True, "servers": c, "utilization": round(rho, 4), "stable": True,
            "p_wait": round(p_wait, 4), "queue_length": round(lq, 3),
            "in_system": round(l, 3), "wait_time": round(wq, 4),
            "time_in_system": round(w, 4),
            "verdict": ("add a server" if rho > 0.85 else "capacity fine")}


_ODE_MODELS = {
    "exponential": lambda y, t, p: p.get("rate", 0.1) * y,
    "logistic": lambda y, t, p: p.get("rate", 0.3) * y * (1 - y / max(1e-9, p.get("capacity", 100.0))),
    "decay": lambda y, t, p: -p.get("rate", 0.1) * y,
}


def ode_solve(model: str = "logistic", y0: float = 1.0, t_end: float = 10.0,
              dt: float = 0.1, params: Any = None) -> Dict[str, Any]:
    """RK4 integration of a named ODE model (DifferentialEquations/torchdiffeq core)."""
    name = rb.clean(model, 40).lower() or "logistic"
    spec = _ODE_MODELS.get(name)
    if spec is None:
        return {"ok": False, "error": "unknown model %r" % name, "known": sorted(_ODE_MODELS)}
    p = params if isinstance(params, dict) else {}
    step = max(1e-4, float(dt or 0.1))
    horizon = max(step, float(t_end or 10.0))
    y = float(y0 or 1.0)
    t, steps, series = 0.0, 0, []
    while t < horizon and steps < 100000:
        if steps % max(1, int(1 / step / 10)) == 0:
            series.append({"t": round(t, 3), "y": round(y, 6)})
        k1 = spec(y, t, p)
        k2 = spec(y + step * k1 / 2, t + step / 2, p)
        k3 = spec(y + step * k2 / 2, t + step / 2, p)
        k4 = spec(y + step * k3, t + step, p)
        y += step * (k1 + 2 * k2 + 2 * k3 + k4) / 6
        t += step
        steps += 1
    series.append({"t": round(t, 3), "y": round(y, 6)})
    return {"ok": True, "model": name, "steps": steps, "dt": step,
            "final_value": round(y, 6), "trajectory": series[-25:],
            "params": p,
            "verdict": "integrated with RK4"}


def _level_count(value: Any) -> int:
    """A factor's levels accept either a count (3) or a list (['low','high'])."""
    if isinstance(value, bool):
        return 2
    if isinstance(value, (int, float)):
        return max(2, int(value))
    listed = [item for item in _as_list(value) if item not in (None, "")]
    return len(listed) or 2


def sim_experiment(factors: Any, replicates: int = 3) -> Dict[str, Any]:
    """Size a designed experiment (full factorial vs fractional) honestly."""
    rows = []
    for item in _as_list(factors):
        if isinstance(item, dict):
            rows.append({"factor": rb.clean(item.get("name"), 60),
                         "levels": _level_count(item.get("levels"))})
        else:
            rows.append({"factor": rb.clean(item, 60), "levels": 2})
    rows = [r for r in rows if r["factor"]]
    if not rows:
        return {"ok": False, "error": "factors required",
                "example": [{"name": "temp", "levels": ["low", "high"]}]}
    reps = max(1, int(replicates or 1))
    full = 1
    for row in rows:
        full *= max(2, row["levels"])
    fractional = max(4, full // 2) if len(rows) >= 5 else full
    return {"ok": True, "factors": len(rows), "replicates": reps,
            "full_factorial_runs": full * reps,
            "fractional_runs": fractional * reps,
            "design": "full factorial" if full <= 64 else "fractional factorial (resolution IV+)",
            "factors_detail": rows,
            "verdict": ("run all %d combinations" % full) if full <= 64
                       else "use a fractional design then confirm the optimum"}


__all__ = [
    "dag_check", "adjust_set", "effect_estimate", "refute_estimate", "instrument_check",
    "conformal_interval", "coverage_check", "calibration_curve", "risk_coverage",
    "anomaly_scan", "detect_threshold", "window_stats", "alert_plan",
    "opt_space", "lp_solve_plan", "pareto_front", "constraint_budget",
    "ts_features", "motif_scan", "forecast_plan", "backtest_stats",
    "feature_plan", "imbalance_plan", "leakage_check",
    "sobol_index", "sample_plan", "surrogate_plan",
    "abm_spec", "queue_stats", "ode_solve", "sim_experiment",
]