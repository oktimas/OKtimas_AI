"""Statistics Engine — REPRODUCIBLE seed, bootstrap CI, pass@k (Chen
et al. 2021 unbiased), paired significance. HUKAM: bina statistical
support ke winner declare NAHI — significance matrix ke bagair verdict
'no statistical support' likha jata hai."""

import math
import random

SEED = 1337                    # ek hi seed poori system mein (audit-ready)


def bootstrap_ci(values, iters=2000, alpha=0.05, seed=SEED):
    vals = [float(v) for v in (values or []) if v is not None]
    if not vals:
        return None, None
    rng = random.Random(seed + len(vals))
    n = len(vals)
    means = []
    for _ in range(iters):
        s = 0.0
        for _ in range(n):
            s += vals[rng.randrange(n)]
        means.append(s / n)
    means.sort()
    lo = means[int(alpha / 2 * iters)]
    hi = means[min(int((1 - alpha / 2) * iters), iters - 1)]
    return round(lo, 4), round(hi, 4)


def mean(values):
    vals = [float(v) for v in (values or []) if v is not None]
    return round(sum(vals) / len(vals), 4) if vals else None


def std(values):
    vals = [float(v) for v in (values or []) if v is not None]
    if len(vals) < 2:
        return 0.0
    mu = sum(vals) / len(vals)
    var = sum((x - mu) ** 2 for x in vals) / (len(vals) - 1)
    return round(math.sqrt(var), 4)


def pass_at_k(n, c, k):
    """Unbiased estimator: 1 - C(n-c,k)/C(n,k). n runs, c successes."""
    if n <= 0 or c < 0 or c > n:
        return 0.0
    if c == 0:
        return 0.0
    if n - c < k:
        return 1.0
    pr = 1.0
    for i in range(k):
        pr *= (n - c - i) / (n - i)
    return round(max(0.0, min(1.0, 1.0 - pr)), 4)


def p_of_diff(scores_a, scores_b, iters=2000, seed=SEED):
    """Task-paired bootstrap on mean difference.
    scores_a/b: {task_id: [score,...]}; tasks dono par common hona chahiye.
    Returns (p_sym, mean_diff) — mean_diff > 0 => agent-A better."""
    common = [t for t in scores_a if t in scores_b]
    if not common:
        return None, None
    rng = random.Random(seed + len(common))
    real = [(sum(scores_a[t]) / len(scores_a[t]) -
             sum(scores_b[t]) / len(scores_b[t])) for t in common]
    real_mean = sum(real) / len(real)
    n = len(real)
    same_sign_incl_zero = 0
    for _ in range(iters):
        s = 0.0
        for _ in range(n):
            s += real[rng.randrange(n)]
        if s * real_mean <= 0:            # bootstrap mean sign-flip par
            same_sign_incl_zero += 1
    p = (same_sign_incl_zero + 1) / (iters + 1)   # add-one (honest, small-n)
    return round(p, 4), round(real_mean, 4)


def agent_stats(scores_by_task):
    """{task: [scores]} -> (mean, variance-std) across all runs."""
    flat = [s for r in (scores_by_task or {}).values() for s in r]
    return mean(flat), std(flat)


def flaky_tasks(scores_by_task, versions_by_task=None):
    """Repeated runs mein mixed-result tasks — flakiness detector.

    {task: [score,...]} -> sorted list of {task, passes, fails, repeats,
    std, verdict}. Flaky = 1 se zyada repeat AUR results mixed (na sab
    pass, na sab fail). Single-repeat tasks yahan NAHI aate (flaky
    kahlaana unfair hoga — wo unknown hai, flaky nahi).

    versions_by_task: {task: [grader_version,...]} — same task ke repeats
    alag grader versions se grade hue to mixed result 'flaky' NAHI,
    'version-skew' hota hai (AGENTS.md #4 reproducibility: grader rules
    evolve hote hain — purane false-negative scores naye rules se mix
    karke agent ko flaky bolna ghair-munzir hai).

    Verdict:
      - 'flaky'          — mixed results (repeats >= 2, same grader version)
      - 'version-skew'   — mixed results AUR mixed grader versions
      - 'stable-pass'    — sab repeats pass
      - 'stable-fail'    — sab repeats fail
    """
    out = []
    for task, scores in (scores_by_task or {}).items():
        vals = [float(s) for s in (scores or []) if s is not None]
        if not vals:
            continue
        n = len(vals)
        versions = [v for v in ((versions_by_task or {}).get(task) or [])
                    if v is not None]
        passes = sum(1 for v in vals if v >= 0.999)
        fails = n - passes
        if n < 2:
            out.append({"task": task, "passes": passes, "fails": fails,
                        "repeats": n, "std": 0.0,
                        "verdict": "unknown (single repeat)"})
            continue
        if passes == 0 or fails == 0:
            verdict = "stable-pass" if passes else "stable-fail"
        elif versions and len(set(versions)) > 1:
            verdict = "version-skew"
        else:
            verdict = "flaky"
        out.append({"task": task, "passes": passes, "fails": fails,
                    "repeats": n, "std": std(vals), "verdict": verdict})
    # flaky pehle (severity = mixed-ness), phir stable
    out.sort(key=lambda d: (d["verdict"] != "flaky", -d.get("std", 0.0),
                            d["task"]))
    return out
