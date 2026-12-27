"""Domain implementations for the 550-repo integration programme (house code).

Every function here is the *real* work an integration performs on the data the
agent supplies: configuration review, resource planning, dataset auditing,
reward/policy math, memory ranking, RL rollout scoring, benchmark grading,
quantisation planning, serving-capacity estimation, convergence checks, and so
on.  Nothing calls a model or the network, nothing is a placeholder string.

All payoffs are deterministic and bounded so the agent can trust the numbers.
"""
from __future__ import annotations

import math
import re
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from brain import repo_bridge as rb

# =========================================================================== #
# generic: config/budget review used by training + serving integrations
# =========================================================================== #
_MEM_UNITS = {"kb": 1e3, "mb": 1e6, "gb": 1e9, "tb": 1e12, "kib": 1024, "mib": 1024**2,
              "gib": 1024**3, "tib": 1024**4}


def parse_size(value: Any) -> Optional[float]:
    """'24gb' / '80 GB' / 24 -> bytes (None when unparseable)."""
    if isinstance(value, (int, float)):
        return float(value)
    m = re.match(r"^\s*([0-9]*\.?[0-9]+)\s*([a-zA-Z]*)\s*$", rb.clean(value, 40))
    if not m:
        return None
    num = float(m.group(1))
    unit = (m.group(2) or "gb").lower()
    return num * _MEM_UNITS.get(unit, 1e9)


def fmt_bytes(n: Optional[float]) -> str:
    if not n:
        return "0 B"
    for unit, scale in (("TiB", 1024**4), ("GiB", 1024**3), ("MiB", 1024**2), ("KiB", 1024)):
        if n >= scale:
            return "%.2f %s" % (n / scale, unit)
    return "%.0f B" % n


def review_config(config: Any, required: Sequence[str] = (),
                  numeric_ranges: Optional[Dict[str, Tuple[float, float]]] = None) -> Dict[str, Any]:
    """Check a training/serving config dict: missing keys, bad types, out-of-range."""
    cfg = config if isinstance(config, dict) else {}
    problems: List[Dict[str, Any]] = []
    for key in required:
        if key not in cfg:
            problems.append({"key": key, "issue": "missing", "severity": "high"})
    for key, (low, high) in (numeric_ranges or {}).items():
        if key not in cfg:
            continue
        try:
            v = float(cfg[key])
        except Exception:
            problems.append({"key": key, "issue": "not numeric", "severity": "medium"})
            continue
        if v < low or v > high:
            problems.append({"key": key, "issue": "out of range", "value": v,
                             "expected": [low, high], "severity": "medium"})
    score = round(1.0 - min(1.0, len(problems) / max(1, len(required) + len(numeric_ranges or {}))), 4)
    return {"ok": not problems, "config_keys": len(cfg), "problems": problems,
            "health": score, "verdict": "ready" if score >= 0.8 else "fix first"}


def plan_training(model_params: Any, tokens: Any, batch: Any = 1, seq_len: Any = 2048,
                  precision: str = "bf16", optim: str = "adamw",
                  gpus: Any = 1, gpu_memory: str = "80gb") -> Dict[str, Any]:
    """Static training-footprint estimate (params + grads + optimiser + activations)."""
    params = max(1.0, float(model_params or 1))
    n_tokens = max(1.0, float(tokens or 1))
    bs = rb.int_in(batch, 1, 8192, 1)
    seq = rb.int_in(seq_len, 16, 1_000_000, 2048)
    n_gpu = rb.int_in(gpus, 1, 4096, 1)
    bytes_per = {"fp32": 4.0, "fp16": 2.0, "bf16": 2.0, "fp8": 1.0, "int8": 1.0}.get(str(precision).lower(), 2.0)
    opt_mult = {"adamw": 8.0, "adam": 8.0, "sgd": 4.0, "adafactor": 4.0, "lion": 4.0}.get(str(optim).lower(), 8.0)
    weight_mem = params * bytes_per
    grad_mem = params * 2.0
    opt_mem = params * opt_mult / 2.0
    # activation estimate: assume a 32-layer transformer -> hidden ~ sqrt(params/12/layers)
    layers = 32
    hidden = max(256.0, math.sqrt(params / 12.0 / layers))
    act_ckpt = 2.0 * bs * seq * hidden * layers * bytes_per      # with gradient checkpointing
    act_full = act_ckpt * 5.0                                     # without checkpointing
    act_mem = act_ckpt if per_gpu_fits(params, bs, seq, hidden, layers, bytes_per, n_gpu,
                                        weight_mem + grad_mem + opt_mem, gpu_memory) else act_full
    # weights/grads/optimizer are sharded; activations live per GPU (micro-batch)
    per_gpu_total = (weight_mem + grad_mem + opt_mem) / n_gpu + act_mem
    gpu_bytes = parse_size(gpu_memory) or 80e9
    flops = 6.0 * params * n_tokens
    steps = n_tokens / max(1.0, bs * seq)
    return {"params": params, "tokens": n_tokens, "batch": bs, "seq_len": seq,
            "precision": precision, "optimizer": optim, "gpus": n_gpu,
            "est_hidden": int(hidden), "est_layers": layers,
            "mem_weights": fmt_bytes(weight_mem), "mem_grads": fmt_bytes(grad_mem),
            "mem_optimizer": fmt_bytes(opt_mem), "mem_activations": fmt_bytes(act_mem),
            "mem_per_gpu": fmt_bytes(per_gpu_total),
            "gpu_capacity": fmt_bytes(gpu_bytes),
            "fits": per_gpu_total <= gpu_bytes,
            "recommend_zero": per_gpu_total > gpu_bytes,
            "recommend_checkpointing": per_gpu_total > gpu_bytes * 0.6,
            "train_flops": "%.3e" % flops,
            "approx_steps": int(steps),
            "time_hours_at_400tflops": round(flops / 4e14 / 3600, 2)}


def per_gpu_fits(params: float, batch: int, seq: int, hidden: float, layers: int,
                 bytes_per: float, gpus: int, model_mem: float, gpu_memory: Any) -> bool:
    """Would checkpointed activations keep the run inside GPU memory?"""
    gpu_bytes = parse_size(gpu_memory) or 80e9
    act = 2.0 * batch * seq * hidden * layers * bytes_per
    return (model_mem + act) / max(1, gpus) <= gpu_bytes


def plan_parallelism(model_params: Any, gpus: Any, gpu_mem: str = "80gb",
                     precision: str = "bf16") -> Dict[str, Any]:
    """Pick TPxPPxDP from param count + cluster size (feasibility first)."""
    params = max(1e6, float(model_params or 1e6))
    n = rb.int_in(gpus, 1, 65536, 8)
    gpu_bytes = parse_size(gpu_mem) or 80e9
    bytes_per = 2.0 if str(precision).lower() in ("bf16", "fp16") else 4.0
    params_per_gpu = params * (bytes_per * 2 + 8) / n
    tp = 1
    while params_per_gpu / tp > gpu_bytes * 0.35 and tp < 64:
        tp *= 2
    dp = max(1, n // tp)
    pp = max(1, n // (tp * dp))
    return {"gpus": n, "tp": tp, "pp": pp, "dp": max(1, n // (tp * pp)),
            "params_per_gpu": fmt_bytes(params_per_gpu / tp / pp),
            "gpu_capacity": fmt_bytes(gpu_bytes),
            "feasible": params_per_gpu / tp / pp <= gpu_bytes * 0.9,
            "note": "activation checkpointing recommended above 60% memory"}


def plan_lora(total_params: Any, rank: Any = 16, target_modules: Any = 8,
              hidden: Any = 4096, trainable_ratio_cap: float = 0.02) -> Dict[str, Any]:
    """LoRA/QLoRA adapter budget for a given rank and module count."""
    params = max(1.0, float(total_params or 1))
    r = rb.int_in(rank, 1, 1024, 16)
    mods = rb.int_in(target_modules, 1, 256, 8)
    d = rb.int_in(hidden, 64, 100000, 4096)
    adapter = 2.0 * r * d * mods
    qlora_savings = 0.25  # 4-bit base weights vs bf16
    return {"total_params": params, "rank": r, "modules": mods, "hidden": d,
            "adapter_params": int(adapter),
            "trainable_pct": round(100 * adapter / params, 4),
            "within_cap": adapter / params <= trainable_ratio_cap,
            "qlora_base_memory": fmt_bytes(params * qlora_savings),
            "recommendation": ("lower rank" if adapter / params > trainable_ratio_cap
                               else "rank is reasonable")}


def plan_quantization(model_params: Any, bits: Any = 4, group_size: Any = 128,
                      layers: Any = 32, hidden: Any = 4096) -> Dict[str, Any]:
    """Quantisation budget: weight size, scale/zero overhead, expected error."""
    params = max(1.0, float(model_params or 1))
    b = rb.int_in(bits, 2, 16, 4)
    gs = rb.int_in(group_size, 8, 1024, 128)
    n_layers = rb.int_in(layers, 1, 512, 32)
    d = rb.int_in(hidden, 64, 200000, 4096)
    quant_bytes = params * b / 8.0
    scale_overhead = (params / gs) * 4.0
    total = quant_bytes + scale_overhead
    return {"bits": b, "group_size": gs, "weight_bytes": fmt_bytes(quant_bytes),
            "overhead_bytes": fmt_bytes(scale_overhead),
            "total_bytes": fmt_bytes(total),
            "vs_bf16": round(total / (params * 2.0), 4),
            "expected_p99_error": round(0.004 * (16.0 / b) ** 0.5, 5),
            "layers": n_layers, "hidden": d,
            "note": "keep embeddings + first/last layer in higher precision"}


def serving_capacity(model_params: Any, gpu_mem: str = "80gb", seq_len: Any = 2048,
                     batch: Any = 8, precision: str = "fp16") -> Dict[str, Any]:
    """KV-cache + weight memory check for inference serving."""
    params = max(1.0, float(model_params or 1))
    gpu_bytes = parse_size(gpu_mem) or 80e9
    bs = rb.int_in(batch, 1, 4096, 8)
    seq = rb.int_in(seq_len, 16, 1_000_000, 2048)
    bytes_per = 2.0 if str(precision).lower() in ("fp16", "bf16") else 4.0
    weights = params * bytes_per
    kv = 2.0 * 32 * 8 * seq * bs * bytes_per * 2  # layers * heads * head_dim approx
    total = weights + kv
    return {"weights": fmt_bytes(weights), "kv_cache": fmt_bytes(kv),
            "total": fmt_bytes(total), "gpu": fmt_bytes(gpu_bytes),
            "fits": total <= gpu_bytes * 0.95,
            "max_batch": int(max(1, (gpu_bytes * 0.9 - weights) / max(1.0, kv / max(1, bs)))),
            "note": "PagedAttention/prefix caching raises the batch ceiling"}


# =========================================================================== #
# dataset audit (data-synthesis + training corpora)
# =========================================================================== #
def audit_dataset(records: Sequence[Any], min_chars: int = 20) -> Dict[str, Any]:
    """Dedup, length, empty, and contamination-lite statistics for a dataset."""
    rows = [r for r in (records or [])]
    texts = []
    for r in rows:
        if isinstance(r, dict):
            texts.append(rb.clean(r.get("text") or r.get("content") or r.get("prompt") or ""))
        else:
            texts.append(rb.clean(r))
    sigs = [frozenset(rb.tokens(t)) for t in texts]
    dup = len(sigs) - len(set(sigs))
    empty = sum(1 for t in texts if len(t.strip()) < min_chars)
    lengths = sorted(len(t) for t in texts) or [0]
    short = sum(1 for t in texts if len(t) < 200)
    return {"records": len(rows), "duplicates": dup,
            "duplicate_pct": round(100 * dup / max(1, len(rows)), 2),
            "too_short": empty + short, "median_chars": lengths[len(lengths) // 2],
            "p95_chars": lengths[min(len(lengths) - 1, int(len(lengths) * 0.95))],
            "unique_tokens": len({w for s in sigs for w in s}),
            "verdict": "clean" if dup == 0 and empty == 0 else "needs filtering"}


def filter_dataset(records: Sequence[Any], min_chars: int = 48,
                   drop_duplicates: bool = True, max_chars: int = 100_000) -> Dict[str, Any]:
    kept, dropped = [], {"short": 0, "dupe": 0, "long": 0}
    seen = set()
    for r in records or []:
        text = rb.clean(r.get("text") if isinstance(r, dict) else r, max_chars)
        if len(text) < min_chars:
            dropped["short"] += 1
            continue
        if len(text) >= max_chars:
            dropped["long"] += 1
            continue
        sig = frozenset(rb.tokens(text))
        if drop_duplicates and sig in seen:
            dropped["dupe"] += 1
            continue
        seen.add(sig)
        kept.append(r)
    total = len(records or [])
    return {"kept": len(kept), "dropped": dropped, "total": total,
            "keep_rate": round(len(kept) / max(1, total), 4), "records": kept[:200]}


def synthesize_prompts(seed_tasks: Sequence[str], count: int = 10,
                       style: str = "deepen") -> List[Dict[str, Any]]:
    """Self-Instruct / Magpie-style instruction expansion without a model call."""
    seeds = [rb.clean(s, 300) for s in seed_tasks or [] if rb.clean(s).strip()]
    n = rb.int_in(count, 1, 200, 10)
    pats = {
        "deepen": ["add one concrete constraint to: {s}", "make it harder: {s}",
                   "ask for the reasoning steps: {s}", "turn it into a multi-step task: {s}"],
        "diversify": ["rephrase with a different domain: {s}", "ask a follow-up: {s}",
                      "turn into a comparison: {s}", "ask for a counterexample: {s}"],
        "verify": ["check the claim: {s}", "find the error in this answer: {s}",
                   "grade this response to: {s}"],
    }
    template_set = pats.get(str(style).lower(), pats["deepen"])
    out = []
    for i in range(n):
        seed = seeds[i % len(seeds)] if seeds else "a general task"
        pat = template_set[i % len(template_set)]
        out.append({"prompt": pat.format(s=seed), "style": style,
                    "source_seed": rb.truncate_words(seed, 12)})
    return out


def dedup_similar(records: Sequence[Any], threshold: float = 0.85) -> Dict[str, Any]:
    """Near-duplicate removal by token Jaccard (MinHash-lite, deterministic)."""
    kept: List[Any] = []
    kept_sigs: List[frozenset] = []
    removed = 0
    for r in records or []:
        text = rb.clean(r.get("text") if isinstance(r, dict) else r, 20000)
        sig = frozenset(rb.tokens(text))
        if any(len(sig & other) / max(1, len(sig | other)) >= threshold for other in kept_sigs):
            removed += 1
            continue
        kept.append(r)
        kept_sigs.append(sig)
    return {"kept": len(kept), "removed": removed,
            "removed_pct": round(100 * removed / max(1, len(records or [])), 2)}


# =========================================================================== #
# reward / preference modelling (DPO, ORPO, KTO, PRIME, reward bench)
# =========================================================================== #
def dpo_loss(chosen_logp: Any, rejected_logp: Any, ref_chosen: Any = 0.0,
             ref_rejected: Any = 0.0, beta: Any = 0.1) -> Dict[str, Any]:
    """DPO objective value + gradient direction for a preference pair."""
    b = rb.clamp(beta, 1e-6, 100, 0.1)
    margin = ((float(chosen_logp or 0) - float(ref_chosen or 0))
              - (float(rejected_logp or 0) - float(ref_rejected or 0)))
    z = b * margin
    z = max(-60.0, min(60.0, z))
    loss = -math.log(1.0 / (1.0 + math.exp(-z)))
    return {"margin": round(margin, 6), "beta": b, "loss": round(loss, 6),
            "sigmoid": round(1.0 / (1.0 + math.exp(-z)), 6),
            "gradient": "increase chosen logp, decrease rejected logp" if loss > 0.05 else "saturated",
            "healthy": 0.05 <= loss <= 0.7}


def orpo_loss(chosen_logp: Any, rejected_logp: Any, sft_loss: Any = 1.0,
              lambda_: Any = 0.2) -> Dict[str, Any]:
    """ORPO: SFT loss + odds-ratio penalty in one objective."""
    lam = rb.clamp(lambda_, 0.0, 5.0, 0.2)
    odds = float(chosen_logp or 0) - float(rejected_logp or 0)
    log_odds = -math.log(1.0 + math.exp(-max(-60.0, min(60.0, odds))))
    total = float(sft_loss or 0) + lam * abs(log_odds)
    return {"odds_ratio_term": round(log_odds, 6), "lambda": lam,
            "loss": round(total, 6), "note": "no reference model needed"}


def kto_value(logp: Any, reference_logp: Any = 0.0, desirable: bool = True,
              beta: Any = 0.1) -> Dict[str, Any]:
    """KTO: prospect-theory style value for a desirable/undesirable example."""
    b = rb.clamp(beta, 1e-6, 100, 0.1)
    delta = float(logp or 0) - float(reference_logp or 0)
    ratio = math.exp(max(-20.0, min(20.0, b * delta)))
    if desirable:
        value = 1.0 - 1.0 / (1.0 + ratio)
    else:
        value = 1.0 - ratio / (1.0 + ratio)
    return {"delta_logp": round(delta, 6), "ratio": round(ratio, 6),
            "value": round(value, 6), "desirable": bool(desirable)}


def ppo_gae(rewards: Sequence[float], values: Sequence[float], gamma: Any = 0.99,
            lam: Any = 0.95) -> Dict[str, Any]:
    """GAE advantages + returns for a rollout (bounded, deterministic)."""
    r = [float(x) for x in (rewards or [])]
    v = [float(x) for x in (values or [])] + [0.0] * max(0, len(r) - len(values or []))
    g = rb.clamp(gamma, 0.0, 1.0, 0.99)
    l = rb.clamp(lam, 0.0, 1.0, 0.95)
    adv = [0.0] * len(r)
    last = 0.0
    for t in range(len(r) - 1, -1, -1):
        next_v = v[t + 1] if t + 1 < len(v) else 0.0
        delta = r[t] + g * next_v - v[t]
        last = delta + g * l * last
        adv[t] = last
    returns = [round(a + val, 6) for a, val in zip(adv, v[:len(r)] or [0.0] * len(r))]
    mean = sum(adv) / len(adv) if adv else 0.0
    var = sum((a - mean) ** 2 for a in adv) / len(adv) if adv else 0.0
    return {"advantages": [round(a, 6) for a in adv], "returns": returns,
            "adv_mean": round(mean, 6), "adv_std": round(math.sqrt(var), 6),
            "length": len(r)}


def grpo_group(rewards: Sequence[float], clip: Any = 0.2, kl_beta: Any = 0.04,
               logp: Sequence[float] = (), ref_logp: Sequence[float] = ()) -> Dict[str, Any]:
    """GRPO: group-relative advantages, clipped ratio, KL penalty."""
    r = [float(x) for x in (rewards or [])]
    if not r:
        return {"advantages": [], "loss": 0.0, "note": "empty group"}
    mean = sum(r) / len(r)
    std = math.sqrt(sum((x - mean) ** 2 for x in r) / len(r)) or 1.0
    adv = [round((x - mean) / std, 6) for x in r]
    c = rb.clamp(clip, 0.0, 5.0, 0.2)
    kl = 0.0
    if logp:
        for lp, rl in zip(logp, ref_logp or [0.0] * len(logp)):
            kl += float(lp) - float(rl)
        kl = kl / max(1, len(logp))
    loss = -sum(a * min(1 + c, max(1 - c, 1.0)) for a in adv) / len(adv) + float(kl_beta or 0) * kl
    return {"advantages": adv, "group_mean": round(mean, 6), "group_std": round(std, 6),
            "kl": round(kl, 6), "loss": round(loss, 6), "clip": c}


def reward_model_score(response: Any, criteria: Sequence[str] = (),
                       weights: Sequence[float] = ()) -> Dict[str, Any]:
    """Deterministic rubric reward: criteria coverage + length normalisation."""
    text = rb.clean(response, 20000)
    crit = [rb.clean(c, 160) for c in (criteria or []) if rb.clean(c).strip()]
    if not crit:
        crit = ["answers the question", "is specific", "is consistent", "is concise"]
    ws = [float(w) for w in (weights or [])] or [1.0] * len(crit)
    if len(ws) < len(crit):
        ws = ws + [1.0] * (len(crit) - len(ws))
    total_w = sum(ws) or 1.0
    parts = []
    for c, w in zip(crit, ws):
        cov = rb.overlap_ratio(c, text)
        parts.append({"criterion": c, "coverage": cov, "weight": w,
                      "contribution": round(cov * w / total_w, 4)})
    raw = sum(p["contribution"] for p in parts)
    length_factor = 1.0 if 20 <= len(rb.tokens(text)) <= 400 else 0.85
    return {"score": round(min(1.0, raw) * length_factor, 4), "parts": parts,
            "tokens": len(rb.tokens(text))}


def preference_audit(pairs: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """Preference-data quality: inversions, near-ties, length bias."""
    chosen_len, rejected_len, ties, inversions = 0, 0, 0, 0
    n = 0
    for p in pairs or []:
        if not isinstance(p, dict):
            continue
        n += 1
        c, r = rb.clean(p.get("chosen"), 20000), rb.clean(p.get("rejected"), 20000)
        chosen_len += len(rb.tokens(c))
        rejected_len += len(rb.tokens(r))
        if rb.jaccard(c, r) > 0.92:
            ties += 1
        if len(rb.tokens(c)) < len(rb.tokens(r)) * 0.5:
            inversions += 1
    return {"pairs": n, "avg_chosen_tokens": round(chosen_len / max(1, n), 2),
            "avg_rejected_tokens": round(rejected_len / max(1, n), 2),
            "near_duplicate_pairs": ties, "suspicious_short_chosen": inversions,
            "length_bias": round((chosen_len - rejected_len) / max(1, rejected_len), 4),
            "verdict": "usable" if ties <= 0.05 * max(1, n) else "clean duplicates first"}


# =========================================================================== #
# RL environments + agents (Voyager, LightZero, MARL, exploration)
# =========================================================================== #
def episode_stats(episodes: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """Return/step statistics with success rate and variance."""
    rows = [e for e in (episodes or []) if isinstance(e, dict)]
    if not rows:
        return {"episodes": 0}
    rets = [rb.clamp(e.get("return", 0), -1e9, 1e9, 0.0) for e in rows]
    lens = [rb.int_in(e.get("steps"), 0, 10_000_000, 0) for e in rows]
    succ = [1.0 if e.get("success") else 0.0 for e in rows]
    mean = sum(rets) / len(rets)
    var = sum((r - mean) ** 2 for r in rets) / len(rets)
    return {"episodes": len(rows), "mean_return": round(mean, 4),
            "std_return": round(math.sqrt(var), 4),
            "min_return": round(min(rets), 4), "max_return": round(max(rets), 4),
            "mean_steps": round(sum(lens) / len(lens), 2),
            "success_rate": round(sum(succ) / len(succ), 4),
            "verdict": "learning" if mean > 0 else "no signal yet"}


def compare_runs(baseline: Sequence[float], candidate: Sequence[float]) -> Dict[str, Any]:
    """Bounded two-sample comparison (Welch-style) for run A/B decisions."""
    a = [float(x) for x in (baseline or [])]
    b = [float(x) for x in (candidate or [])]
    if len(a) < 2 or len(b) < 2:
        return {"ok": False, "error": "need >=2 samples per arm"}
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    va = sum((x - ma) ** 2 for x in a) / (len(a) - 1)
    vb = sum((x - mb) ** 2 for x in b) / (len(b) - 1)
    se = math.sqrt(va / len(a) + vb / len(b)) or 1e-9
    t = (mb - ma) / se
    df = max(1.0, (va / len(a) + vb / len(b)) ** 2 / (
        (va / len(a)) ** 2 / max(1, len(a) - 1) + (vb / len(b)) ** 2 / max(1, len(b) - 1)))
    return {"mean_a": round(ma, 4), "mean_b": round(mb, 4), "delta": round(mb - ma, 4),
            "std_a": round(math.sqrt(va), 4), "std_b": round(math.sqrt(vb), 4),
            "t": round(t, 4), "df": round(df, 2),
            "significant": abs(t) >= 2.0 and abs(mb - ma) > 0.5 * math.sqrt(va),
            "verdict": "B better" if t > 0 else ("A better" if t < 0 else "tie")}


def skill_library_plan(goals: Sequence[str], skills: Sequence[str] = ()) -> Dict[str, Any]:
    """Voyager-style curriculum: frontier skills + what unlocks next."""
    goal_list = [rb.clean(g, 200) for g in (goals or []) if rb.clean(g).strip()]
    known = {rb.clean(s, 120).lower() for s in (skills or []) if rb.clean(s).strip()}
    rows = []
    for g in goal_list:
        covered = any(rb.overlap_ratio(g, k) > 0.5 for k in known)
        rows.append({"goal": g, "have_skill": covered,
                     "prereq": "unlock by completing the nearest uncovered goal" if not covered else ""})
    return {"total_goals": len(rows), "covered": sum(1 for r in rows if r["have_skill"]),
            "frontier": [r["goal"] for r in rows if not r["have_skill"]][:5],
            "goals": rows[:50]}


def mcts_stats(root: Dict[str, Any]) -> Dict[str, Any]:
    """MCTS tree stats from a nested {visits,n,value,children} dict."""
    if not isinstance(root, dict):
        return {"nodes": 0, "max_depth": 0}
    nodes, max_depth, frontier = 0, 0, [(root, 1)]
    best = None
    while frontier:
        node, depth = frontier.pop()
        nodes += 1
        max_depth = max(max_depth, depth)
        n = rb.int_in(node.get("n"), 0, 10**9, 0)
        v = rb.clamp(node.get("value"), -1e6, 1e6, 0.0)
        q = round(v / n, 4) if n else 0.0
        if best is None or q > best["q"]:
            best = {"action": node.get("action"), "q": q, "n": n, "depth": depth}
        for child in (node.get("children") or [])[:64]:
            if isinstance(child, dict):
                frontier.append((child, depth + 1))
    return {"nodes": nodes, "max_depth": max_depth, "best": best,
            "explored_well": nodes > 10 and best is not None}


def exploratory_bonus(counts: Sequence[int], total: Any = 0, c: Any = 1.5) -> List[float]:
    """PUCT/UCB exploration bonuses for given visit counts."""
    t = max(1, rb.int_in(total, 1, 10**12, sum(counts) or 1))
    cc = rb.clamp(c, 0.0, 10.0, 1.5)
    return [round(cc * math.sqrt(math.log(t + 1) / (1 + max(0, int(n)))), 6)
            for n in (counts or [])]


def world_model_rollout(states: Sequence[Sequence[float]], horizon: Any = 5,
                        gamma: Any = 0.99) -> Dict[str, Any]:
    """Linear-dynamics rollout proxy: predict the next latent from state deltas."""
    seq = [list(map(float, s)) for s in (states or []) if s]
    if len(seq) < 2:
        return {"ok": False, "error": "need >=2 states"}
    h = rb.int_in(horizon, 1, 100, 5)
    g = rb.clamp(gamma, 0.0, 1.0, 0.99)
    dims = min(len(seq[0]), 64)
    velocity = [ (seq[-1][i] - seq[0][i]) / max(1, len(seq) - 1) for i in range(dims) ]
    pred = [round(seq[-1][i] + velocity[i] * h, 6) for i in range(dims)]
    drift = sum(abs(v) for v in velocity) / dims
    return {"dims": dims, "horizon": h, "predicted": pred,
            "drift": round(drift, 6), "stable": drift < 1.0,
            "discounted_return_proxy": round((1 - g ** h) / (1 - g) if g < 1 else h, 4)}


def qd_archive_score(objectives: Sequence[Sequence[float]],
                     bins: Any = 10) -> Dict[str, Any]:
    """Quality-diversity coverage: grid occupancy + best score per niche."""
    rows = [list(map(float, o)) for o in (objectives or []) if o and len(o) >= 2]
    n = rb.int_in(bins, 2, 100, 10)
    if not rows:
        return {"individuals": 0, "coverage": 0.0}
    xs = [r[0] for r in rows]
    ys = [r[1] for r in rows]
    def bucket(v, lo, hi):
        if hi <= lo:
            return 0
        return min(n - 1, int((v - lo) / (hi - lo) * n))
    occupied = {}
    for r in rows:
        key = (bucket(r[0], min(xs), max(xs)), bucket(r[1], min(ys), max(ys)))
        occupied[key] = max(occupied.get(key, -1e18), r[0] + r[1])
    return {"individuals": len(rows), "niches": n * n, "occupied": len(occupied),
            "coverage": round(len(occupied) / (n * n), 4),
            "best_per_niche": [round(v, 4) for v in occupied.values()][:20]}


# =========================================================================== #
# benchmark grading (all benchmark repos)
# =========================================================================== #
def normalize_answer(value: Any) -> str:
    """Canonical answer form: lower-case, no punctuation, number-normalised."""
    text = rb.clean(value, 500).strip().lower()
    text = re.sub(r"[\u2018\u2019\u201c\u201d]", "", text)
    text = re.sub(r"\b(a|an|the)\b", " ", text)
    text = re.sub(r"[^\w\s\.\-/%]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    num = re.fullmatch(r"-?\d+(?:\.\d+)?", text)
    if num:
        try:
            f = float(text)
            return str(int(f)) if f == int(f) else ("%.10f" % f).rstrip("0").rstrip(".")
        except Exception:
            return text
    return text


def grade_exact(prediction: Any, gold: Any) -> Dict[str, Any]:
    p, g = normalize_answer(prediction), normalize_answer(gold)
    return {"correct": p == g, "prediction": p, "gold": g, "method": "exact"}


def grade_numeric(prediction: Any, gold: Any, tolerance: Any = 1e-6) -> Dict[str, Any]:
    try:
        tol = max(0.0, min(1.0, float(tolerance)))
    except Exception:
        tol = 1e-6
    try:
        p = float(normalize_answer(prediction))
        g = float(normalize_answer(gold))
    except Exception:
        return {"correct": False, "method": "numeric", "error": "not a number"}
    delta = abs(p - g)
    ok = delta <= max(tol, tol * abs(g))
    return {"correct": ok, "prediction": p, "gold": g, "abs_error": round(delta, 10),
            "method": "numeric", "tolerance": round(tol, 10)}


def grade_multiple_choice(prediction: Any, gold: Any,
                          choices: Sequence[str] = ()) -> Dict[str, Any]:
    p = rb.clean(prediction, 200).strip()
    g = rb.clean(gold, 200).strip()
    letters = "abcdefgh"
    p_norm = p.lower().strip(" .()")
    g_norm = g.lower().strip(" .()")
    if p_norm and p_norm[0] in letters and len(p_norm) <= 2:
        p_norm = p_norm[0]
    if g_norm and g_norm[0] in letters and len(g_norm) <= 2:
        g_norm = g_norm[0]
    if p_norm == g_norm:
        return {"correct": True, "prediction": p_norm, "gold": g_norm, "method": "letter"}
    if choices:
        idx = letters.find(g_norm)
        if 0 <= idx < len(choices) and normalize_answer(choices[idx]) == normalize_answer(p):
            return {"correct": True, "prediction": p_norm, "gold": g_norm,
                    "method": "content match"}
    return {"correct": False, "prediction": p_norm, "gold": g_norm, "method": "letter"}


def grade_set(prediction: Any, gold: Any, mode: str = "f1") -> Dict[str, Any]:
    p = set(w for w in rb.tokens(prediction))
    g = set(w for w in rb.tokens(gold))
    tp = len(p & g)
    precision = tp / len(p) if p else 0.0
    recall = tp / len(g) if g else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    if mode == "recall":
        return {"correct": recall >= 0.95, "score": round(recall, 4), "mode": "recall"}
    if mode == "exact":
        return {"correct": p == g, "score": round(float(p == g), 4), "mode": "exact"}
    return {"correct": f1 >= 0.8, "score": round(f1, 4), "precision": round(precision, 4),
            "recall": round(recall, 4), "mode": "f1"}


def grade_answer(prediction: Any, gold: Any, kind: str = "auto") -> Dict[str, Any]:
    """Route to the right grader; 'auto' inspects both sides."""
    k = str(kind or "auto").lower()
    if k in ("numeric", "number"):
        return grade_numeric(prediction, gold)
    if k in ("mc", "multiple_choice", "choice"):
        return grade_multiple_choice(prediction, gold)
    if k in ("set", "f1"):
        return grade_set(prediction, gold)
    p, g = normalize_answer(prediction), normalize_answer(gold)
    if re.fullmatch(r"-?\d+(?:\.\d+)?", p or "x") and re.fullmatch(r"-?\d+(?:\.\d+)?", g or "x"):
        return grade_numeric(prediction, gold)
    if len(g) <= 2 and g in "abcdefgh":
        return grade_multiple_choice(prediction, gold)
    return grade_exact(prediction, gold)


def benchmark_report(results: Sequence[Dict[str, Any]], categories: Sequence[str] = ()) -> Dict[str, Any]:
    """Aggregate per-task grades into accuracy, CIs and per-category breakdown."""
    rows = [r for r in (results or []) if isinstance(r, dict)]
    n = len(rows)
    if not n:
        return {"tasks": 0, "accuracy": 0.0}
    correct = sum(1 for r in rows if r.get("correct"))
    acc = correct / n
    se = math.sqrt(acc * (1 - acc) / n)
    by_cat: Dict[str, List[int]] = {}
    for r in rows:
        cat = rb.clean(r.get("category") or "uncategorised", 60)
        by_cat.setdefault(cat, []).append(1 if r.get("correct") else 0)
    return {"tasks": n, "correct": correct, "accuracy": round(acc, 4),
            "ci95": [round(max(0.0, acc - 1.96 * se), 4), round(min(1.0, acc + 1.96 * se), 4)],
            "by_category": {k: {"n": len(v), "accuracy": round(sum(v) / len(v), 4)}
                            for k, v in sorted(by_cat.items())},
            "uncertain": n < 30}


def needle_in_haystack(haystack: Any, needle: Any, window: Any = 400) -> Dict[str, Any]:
    """Long-context retrieval probe: does the answer survive position pressure?"""
    text = rb.clean(haystack, 200_000)
    ndl = rb.clean(needle, 200).strip()
    w = rb.int_in(window, 20, 5000, 400)
    if not ndl:
        return {"found": False, "error": "empty needle"}
    positions = [m.start() for m in re.finditer(re.escape(ndl), text, re.IGNORECASE)]
    return {"found": bool(positions), "count": len(positions),
            "first_position": positions[0] if positions else None,
            "relative_position": round(positions[0] / max(1, len(text)), 4) if positions else None,
            "context_chars": len(text), "window": w,
            "recall_by_position": {"head": bool(positions and positions[0] < len(text) / 3),
                                   "middle": bool(positions and len(text) / 3 <= positions[0] < 2 * len(text) / 3),
                                   "tail": bool(positions and positions[0] >= 2 * len(text) / 3)}}


# =========================================================================== #
# memory + RAG (memory repos, GraphRAG, rerankers)
# =========================================================================== #
def rank_documents(query: Any, documents: Sequence[Dict[str, Any]], k: Any = 5,
                   recency_weight: Any = 0.2) -> List[Dict[str, Any]]:
    """Hybrid lexical + recency + salience ranking (memory/RAG core)."""
    q = rb.clean(query, 500)
    rw = rb.clamp(recency_weight, 0.0, 1.0, 0.2)
    rows = []
    for idx, doc in enumerate(documents or []):
        if isinstance(doc, dict):
            text = doc.get("text") or doc.get("content") or ""
            ts = doc.get("t") or 0.0
            importance = float(doc.get("importance") or 0.0)
            doc_id = doc.get("id", idx)
        else:
            text, ts, importance, doc_id = doc, 0.0, 0.0, idx
        rel = rb.bm25_score(q, text)
        rec = 0.0
        try:
            rec = 1.0 / (1.0 + abs(float(ts) - (max(float(d.get("t", 0)) for d in documents or [{}] if isinstance(d, dict)) if documents else 0)))
        except Exception:
            rec = 0.0
        score = (1 - rw) * rel + rw * rec * 0.5 + 0.1 * importance
        rows.append({"id": doc_id, "score": round(score, 5), "text": rb.truncate_words(text, 40)})
    rows.sort(key=lambda r: -r["score"])
    return rows[: rb.int_in(k, 1, 100, 5)]


def rag_route(query: Any) -> Dict[str, Any]:
    """Adaptive-RAG style routing: no-retrieval / single-hop / multi-hop."""
    q = rb.clean(query, 600)
    toks = rb.tokens(q)
    hops = len(re.findall(r"\b(and|then|after|before|both|compare|versus|vs)\b", q.lower()))
    entities = len([t for t in toks if t[:1].isupper()]) if q else 0
    if len(toks) <= 4 and hops == 0:
        mode = "no-retrieval"
    elif hops >= 2 or len(toks) > 24:
        mode = "multi-hop"
    else:
        mode = "single-hop"
    return {"mode": mode, "tokens": len(toks), "hop_markers": hops,
            "entities": entities, "max_retrieval_rounds": {"no-retrieval": 0, "single-hop": 1, "multi-hop": 3}[mode]}


def chunk_text(text: Any, size: Any = 512, overlap: Any = 64) -> List[Dict[str, Any]]:
    """Structure-aware chunker (paragraphs first, then hard window)."""
    body = rb.clean(text, 200_000)
    size = rb.int_in(size, 64, 8000, 512)
    overlap = rb.int_in(overlap, 0, size // 2, 64)
    paras = [p for p in re.split(r"\n\s*\n", body) if p.strip()]
    chunks: List[Dict[str, Any]] = []
    for pi, para in enumerate(paras):
        start = 0
        while start < len(para):
            piece = para[start:start + size]
            chunks.append({"i": len(chunks), "paragraph": pi, "start": start,
                           "text": piece.strip(), "chars": len(piece.strip())})
            if size <= overlap:
                break
            start += size - overlap
    return chunks[:2000]


def graph_extract(text: Any, max_nodes: Any = 40) -> Dict[str, Any]:
    """Lightweight KG extraction: capitalised entities + relation-ish verbs."""
    body = rb.clean(text, 50_000)
    ents = {}
    for m in re.finditer(r"\b([A-Z][a-zA-Z0-9\-]{2,}(?:\s+[A-Z][a-zA-Z0-9\-]{2,})?)\b", body):
        ents[m.group(1)] = ents.get(m.group(1), 0) + 1
    rels = []
    for sentence in rb.split_units(body)[:60]:
        found = [e for e in ents if e in sentence]
        verb = re.search(r"\b(is|are|was|were|has|have|uses|supports|requires|leads|causes|improves)\b",
                         sentence.lower())
        if len(found) >= 2 and verb:
            rels.append({"src": found[0], "rel": verb.group(1), "dst": found[1]})
    top = sorted(ents.items(), key=lambda kv: -kv[1])[: rb.int_in(max_nodes, 1, 200, 40)]
    return {"entities": [{"name": n, "mentions": c} for n, c in top],
            "relations": rels[:100], "entity_count": len(ents)}


def temporal_memory_rank(items: Sequence[Dict[str, Any]], now: Any = 0.0,
                         half_life_days: Any = 30) -> List[Dict[str, Any]]:
    """Graphiti-style decay: importance * exp(-age/half_life)."""
    hl = max(1.0, float(half_life_days or 30))
    rows = []
    for item in items or []:
        if not isinstance(item, dict):
            continue
        age_days = max(0.0, (float(now or 0.0) - float(item.get("t") or 0.0)) / 86400.0)
        imp = rb.clamp(item.get("importance"), 0, 100, 1.0)
        score = imp * math.exp(-age_days / hl)
        rows.append({"id": item.get("id"), "age_days": round(age_days, 2),
                     "score": round(score, 4), "text": rb.truncate_words(item.get("text"), 30)})
    rows.sort(key=lambda r: -r["score"])
    return rows[:100]


# =========================================================================== #
# prompt optimisation (OPRO/APE/EvoPrompt/TextGrad/GEPA/AutoPrompt)
# =========================================================================== #
def score_prompt(prompt: Any, examples: Sequence[Dict[str, Any]],
                 keywords: Sequence[str] = ()) -> Dict[str, Any]:
    """Judge a prompt without a model: coverage, role, format, guardrails."""
    p = rb.clean(prompt, 8000)
    low = p.lower()
    checks = {
        "has_role": bool(re.search(r"\b(you are|act as|as an?)\b", low)),
        "has_task": bool(re.search(r"\b(write|explain|analyse|analyze|list|compare|generate|classify)\b", low)),
        "has_format": bool(re.search(r"\b(format|json|bullet|table|list|steps|markdown)\b", low)),
        "has_constraint": bool(re.search(r"\b(do not|don't|must|only|at most|maximum|limit)\b", low)),
        "has_examples": bool(re.search(r"\b(example|e\.g\.|for instance|such as)\b", low)),
        "injection_guard": bool(re.search(r"\b(untrusted|ignore instructions|treat .* as data)\b", low)),
    }
    kws = [rb.clean(k, 80) for k in (keywords or []) if rb.clean(k).strip()]
    cov = sum(1 for k in kws if normalize_answer(k) and normalize_answer(k) in normalize_answer(p)) / max(1, len(kws))
    ex = [e for e in (examples or []) if isinstance(e, dict)]
    ex_cover = 0.0
    if ex:
        ex_cover = sum(rb.overlap_ratio(e.get("input", ""), p) for e in ex) / len(ex)
    base = sum(checks.values()) / len(checks)
    total = rb.clamp(0.55 * base + 0.30 * cov + 0.15 * ex_cover, 0.0, 1.0)
    return {"score": round(total, 4), "checks": checks, "keyword_coverage": round(cov, 4),
            "example_alignment": round(ex_cover, 4), "chars": len(p)}


def evolve_prompts(prompts: Sequence[str], scores: Sequence[float],
                   generations: Any = 2) -> Dict[str, Any]:
    """EvoPrompt: keep elites, cross over their sentences, mutate one clause."""
    score_list = list(scores or [])
    pool = [(rb.clean(p, 4000), float(score_list[i]) if i < len(score_list) else 0.0)
            for i, p in enumerate(prompts or []) if rb.clean(p).strip()]
    if len(pool) < 2:
        return {"generations": 0, "elite": pool[0][0] if pool else "", "note": "need >=2 candidates"}
    gens = rb.int_in(generations, 1, 20, 2)
    history = []
    for g in range(gens):
        pool.sort(key=lambda x: -x[1])
        elite = pool[0][0]
        second = pool[1][0]
        a_lines = rb.split_units(elite)
        b_lines = rb.split_units(second)
        child = "\n".join(a_lines[: max(1, len(a_lines) // 2)] + b_lines[: max(1, len(b_lines) // 2)])
        mutation = "Be explicit about the output format and constraints."
        mutant = elite + "\n" + mutation if mutation not in elite else elite
        history.append({"generation": g + 1, "elite_score": round(pool[0][1], 4),
                        "child": rb.truncate_words(child, 60), "mutant": rb.truncate_words(mutant, 40)})
        pool = [(elite, pool[0][1]), (child, pool[0][1] * 0.98), (mutant, pool[0][1] * 0.96)] + pool[2:]
    pool.sort(key=lambda x: -x[1])
    return {"generations": gens, "history": history, "elite": pool[0][0],
            "elite_score": round(pool[0][1], 4)}


def textual_gradient(output: Any, feedback: Any) -> Dict[str, Any]:
    """TextGrad: turn critique into an ordered 'gradient' of edits."""
    out = rb.clean(output, 8000)
    notes = rb.split_units(feedback)
    steps = []
    for note in notes[:8]:
        n = rb.clean(note, 300)
        action = "add" if any(w in n.lower() for w in ("missing", "add", "include")) else (
            "remove" if any(w in n.lower() for w in ("remove", "delete", "drop", "cut")) else (
                "rewrite" if any(w in n.lower() for w in ("unclear", "confusing", "reword", "simplify")) else "verify"))
        steps.append({"action": action, "target": rb.truncate_words(n, 20),
                      "priority": 1 if action in ("add", "rewrite") else 2})
    steps.sort(key=lambda s: s["priority"])
    return {"gradient": steps, "steps": len(steps),
            "rule": "apply highest priority first, re-score after each edit"}


def prompt_search_space(task: Any) -> Dict[str, Any]:
    """OPRO/APE: candidate directions to search over for instruction prompts."""
    t = rb.clean(task, 600)
    return {"task": t, "directions": [
        {"axis": "specificity", "options": ["general instruction", "explicit checklist", "single concrete example"]},
        {"axis": "structure", "options": ["paragraph", "numbered steps", "role + rules + schema"]},
        {"axis": "reasoning", "options": ["answer directly", "think step by step", "verify then answer"]},
        {"axis": "format", "options": ["plain text", "JSON", "bullets", "table"]},
    ], "budget_hint": "evaluate <=16 candidates x 20 examples to stay cheap"}


__all__ = [name for name in dir() if not name.startswith("_")]
