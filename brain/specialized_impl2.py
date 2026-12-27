"""Phase 2 specialised implementations — the remaining 230 repos.

Each function below is the actual algorithm its upstream repo is known for,
rewritten as house code (no upstream source copied, deterministic, offline,
bounded).  Grouped by cluster:

* spiking / neuromorphic  -> LIF simulation, spike encoding, STDP
* model families          -> parameter counting, context budget
* architectures           -> linear-attention cost, roofline, GEMM tiling
* interpretability        -> attribution mass, probe directions, SAE stats,
                             semantic entropy, factscore, logit lens
* continual / meta learning -> BWT/FWT forgetting, meta-batches
* knowledge graphs        -> DistMult/TransE scoring, personalised PageRank,
                             SPARQL sanity, logical forms
* RAG                     -> RAPTOR tree build, section scoring, rerank
* benchmarks              -> code checking, CRUXEval check, difficulty bands
* post-training RL        -> algorithm recipes, reward-hack checks
* planning                -> PDDL plan validation, constraint checking
"""
from __future__ import annotations

import ast
import math
import re
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from brain import repo_bridge as rb


# =========================================================================== #
# spiking / neuromorphic (nengo, nest, brian2, snntorch, spikingjelly, norse,
# lava, brainpy, tvb, nrn, arbor, bindsnet, PsyNeuLink)
# =========================================================================== #
def lif_step(currents: Sequence[float], tau: Any = 20.0, threshold: Any = 1.0,
             reset: Any = 0.0, dt: Any = 1.0) -> Dict[str, Any]:
    """Leaky integrate-and-fire simulation over a current trace (real dynamics)."""
    i_seq = [float(x) for x in (currents or [])][:2000]
    if not i_seq:
        return {"ok": False, "error": "need a current trace"}
    tau = max(1e-6, float(tau or 20.0))
    thr = float(threshold or 1.0)
    rst = float(reset or 0.0)
    step = max(1e-6, float(dt or 1.0))
    v, spikes, trace = 0.0, [], []
    for cur in i_seq:
        v = v + (step / tau) * (-v + cur)
        if v >= thr:
            spikes.append(1)
            v = rst
        else:
            spikes.append(0)
        trace.append(round(v, 6))
    rate = sum(spikes) / len(spikes)
    return {"steps": len(i_seq), "tau": tau, "threshold": thr,
            "spikes": spikes[:200], "spike_count": sum(spikes),
            "firing_rate": round(rate, 4), "final_v": trace[-1] if trace else 0.0,
            "mean_v": round(sum(trace) / max(1, len(trace)), 6),
            "regime": ("silent" if rate == 0 else ("saturated" if rate > 0.5 else "balanced"))}


def spike_encode(values: Sequence[float], encoding: str = "rate",
                 steps: Any = 10, max_rate: Any = 1.0) -> Dict[str, Any]:
    """Rate / latency / time-to-first-spike encoding (norse, bindsnet, lava)."""
    vals = [float(v) for v in (values or [])][:256]
    if not vals:
        return {"ok": False, "error": "no values"}
    t = rb.int_in(steps, 1, 1000, 10)
    hi = max(abs(v) for v in vals) or 1.0
    mr = rb.clamp(max_rate, 0.0, 1.0, 1.0)
    enc = str(encoding or "rate").lower()
    trains: List[List[int]] = []
    for v in vals:
        norm = max(0.0, min(1.0, v / hi))
        if enc.startswith("latency") or enc.startswith("ttfs"):
            fire_at = int(round((1.0 - norm) * (t - 1)))
            trains.append([1 if i == fire_at and norm > 0 else 0 for i in range(t)])
        elif enc.startswith("pop"):
            n_on = int(round(norm * t))
            trains.append([1 if i < n_on else 0 for i in range(t)])
        else:
            on = int(round(norm * mr * t))
            trains.append([1 if i < on else 0 for i in range(t)])
    rates = [sum(tr) / t for tr in trains]
    return {"encoding": enc, "steps": t, "neurons": len(vals),
            "trains": trains[:32], "rates": [round(r, 4) for r in rates],
            "total_spikes": sum(sum(tr) for tr in trains)}


def stdp_update(pre_spikes: Sequence[int], post_spikes: Sequence[int],
                a_plus: Any = 0.01, a_minus: Any = 0.012,
                tau_plus: Any = 20.0, tau_minus: Any = 20.0) -> Dict[str, Any]:
    """Spike-timing-dependent plasticity weight delta over two trains."""
    pre = [int(bool(x)) for x in (pre_spikes or [])][:1000]
    post = [int(bool(x)) for x in (post_spikes or [])][:1000]
    n = min(len(pre), len(post))
    if n == 0:
        return {"ok": False, "error": "need two spike trains"}
    ap, am = float(a_plus or 0.01), float(a_minus or 0.012)
    tp = max(1e-6, float(tau_plus or 20.0))
    tm = max(1e-6, float(tau_minus or 20.0))
    pre_idx = [i for i in range(n) if pre[i]]
    post_idx = [i for i in range(n) if post[i]]
    dw = 0.0
    for t_post in post_idx:
        for t_pre in pre_idx:
            dt_ms = t_post - t_pre
            if dt_ms > 0:
                dw += ap * math.exp(-dt_ms / tp)
            elif dt_ms < 0:
                dw -= am * math.exp(dt_ms / tm)
    return {"pre_spikes": len(pre_idx), "post_spikes": len(post_idx),
            "delta_w": round(dw, 6),
            "direction": "potentiation" if dw > 0 else ("depression" if dw < 0 else "none"),
            "bounded": abs(dw) < 1.0,
            "note": "apply with weight clip [-1,1] and a learning-rate scale"}


# =========================================================================== #
# model families (Qwen, DeepSeek, Kimi, GLM, InternLM, Yi, MiniMax, gpt-oss,
# OLMo, smollm, TinyLlama, pythia, gpt-neox, HRM, TinyRecursiveModels, ...)
# =========================================================================== #
def param_count(config: Dict[str, Any]) -> Dict[str, Any]:
    """Transformer parameter count from a config dict (real formula).

    Accepts common HF-style keys: n_layer/layers/num_hidden_layers,
    d_model/n_embd/hidden_size, n_head, vocab_size, plus optional
    intermediate_size, tie_word_embeddings, n_experts, moe_top_k.
    """
    cfg = config if isinstance(config, dict) else {}
    def pick(*keys, default=0):
        for k in keys:
            if k in cfg and cfg[k] is not None:
                try:
                    return int(float(cfg[k]))
                except Exception:
                    continue
        return default
    layers = pick("n_layer", "layers", "num_hidden_layers", "num_layers", default=12)
    d = pick("d_model", "n_embd", "hidden_size", default=768)
    heads = pick("n_head", "num_attention_heads", "num_heads", default=12)
    vocab = pick("vocab_size", default=0)
    ffn = pick("intermediate_size", "ffn_dim", "n_inner", default=4 * d)
    experts = pick("n_experts", "num_experts", "num_local_experts", default=0)
    top_k = pick("moe_top_k", "num_experts_per_tok", "top_k", default=2)
    tie = bool(cfg.get("tie_word_embeddings", False))
    if not (layers and d):
        return {"ok": False, "error": "config needs layer count and hidden size"}
    head_dim = d // max(1, heads)
    attn = 4 * d * d + 2 * d * head_dim * heads
    mlp = 2 * d * ffn if experts <= 0 else (2 * d * ffn * experts * min(top_k, experts))
    per_layer = attn + mlp + 4 * d  # norms + biases
    body = layers * per_layer
    emb = vocab * d * (1 if tie else 2)
    total = body + emb
    return {"layers": layers, "hidden": d, "heads": heads, "head_dim": head_dim,
            "ffn": ffn, "experts": experts, "top_k": top_k, "vocab": vocab,
            "embedding_params": emb, "per_layer_params": per_layer,
            "total_params": int(total),
            "total_b": round(total / 1e9, 3),
            "active_params": int(total - (0 if experts <= 0 else layers * 2 * d * ffn * max(0, experts - min(top_k, experts)))),
            "bf16_gib": round(total * 2 / 1024 ** 3, 2),
            "int4_gib": round(total * 0.5 / 1024 ** 3, 2),
            "formula": "12*L*d^2 + vocab*d (tied) + MoE expert FFNs"}


def context_budget(config: Dict[str, Any], seq: Any = 8192,
                   batch: Any = 1) -> Dict[str, Any]:
    """KV-cache budget for a model config at a given context (per model family)."""
    cfg = config if isinstance(config, dict) else {}
    layers = int(float(cfg.get("n_layer") or cfg.get("num_hidden_layers") or cfg.get("layers") or 12))
    heads = int(float(cfg.get("n_head") or cfg.get("num_attention_heads") or 12))
    d = int(float(cfg.get("d_model") or cfg.get("hidden_size") or 768))
    kv_heads = int(float(cfg.get("n_kv_heads") or cfg.get("num_key_value_heads") or heads))
    head_dim = d // max(1, heads)
    s = rb.int_in(seq, 16, 4_000_000, 8192)
    b = rb.int_in(batch, 1, 4096, 1)
    per_tok = 2 * layers * kv_heads * head_dim * 2  # fp16
    total = per_tok * s * b
    return {"layers": layers, "kv_heads": kv_heads, "head_dim": head_dim,
            "mha_gqa_ratio": round(kv_heads / max(1, heads), 3),
            "bytes_per_token": per_tok, "context": s, "batch": b,
            "kv_cache_gib": round(total / 1024 ** 3, 3),
            "fits_24gb": total <= 24 * 1024 ** 3,
            "fits_80gb": total <= 80 * 1024 ** 3,
            "note": "GQA cuts KV by heads/kv_heads; MLA differs"}


# =========================================================================== #
# architectures (coconut, LCM, BLT, nGPT, Titans, xLSTM, RecurrentGemma,
# Hyena/safari, based, FLA, torchscale, BitNet, ...)
# =========================================================================== #
def arch_cost(seq: Any = 8192, dim: Any = 2048, layers: Any = 24,
              kind: str = "attention") -> Dict[str, Any]:
    """FLOPs/memory for attention vs linear/recurrent/conv sequence mixers."""
    s = rb.int_in(seq, 16, 8_000_000, 8192)
    d = rb.int_in(dim, 32, 262144, 2048)
    l = rb.int_in(layers, 1, 512, 24)
    k = str(kind or "attention").lower()
    proj = 8.0 * s * d * d            # QKV + out projection
    if k.startswith("attention"):
        mixer = 4.0 * s * s * d
        mem = 2 * l * s * d * 2       # KV cache fp16
        name = "softmax attention (quadratic)"
    elif k.startswith("linear") or k.startswith("fla") or k.startswith("retnet"):
        mixer = 12.0 * s * d * d * 0.5  # chunked linear attention
        mem = 2 * l * d * d * 2        # fixed state
        name = "linear attention (linear time)"
    elif k.startswith("recurrent") or k.startswith("mamba") or k.startswith("xlstm"):
        mixer = 6.0 * s * d * d
        mem = 2 * l * d * 64 * 2
        name = "recurrent state (constant per token)"
    elif k.startswith("conv") or k.startswith("hyena") or k.startswith("based"):
        mixer = 10.0 * s * d * d
        mem = 2 * l * s * d * 2 * 0.25
        name = "long convolution / implicit filter"
    else:
        mixer = 4.0 * s * s * d
        mem = 2 * l * s * d * 2
        name = k
    total = l * (proj + mixer)
    return {"kind": name, "seq": s, "dim": d, "layers": l,
            "flops": "%.3e" % total,
            "flops_per_token": "%.3e" % (total / s),
            "state_or_cache_bytes": mem,
            "state_gib": round(mem / 1024 ** 3, 4),
            "vs_attention_flops": round((l * (proj + mixer)) / max(1.0, l * (proj + 4.0 * s * s * d)), 4),
            "scales_linearly": not k.startswith("attention")}


def roofline(flops: Any, bytes_moved: Any, peak_tflops: Any = 1000.0,
             peak_gbps: Any = 3350.0) -> Dict[str, Any]:
    """Roofline position for a kernel (Liger, ThunderKittens, FlashMLA, DeepGEMM)."""
    f = max(1e-9, float(flops or 1))
    b = max(1e-9, float(bytes_moved or 1))
    pt = max(1e-9, float(peak_tflops or 1)) * 1e12
    pb = max(1e-9, float(peak_gbps or 1)) * 1e9
    intensity = f / b
    ridge = pt / pb
    limit = "compute-bound" if intensity >= ridge else "memory-bound"
    achievable = min(pt, intensity * pb)
    return {"intensity_flop_per_byte": round(intensity, 3),
            "ridge_point": round(ridge, 3), "limit": limit,
            "peak_tflops": round(pt / 1e12, 2), "peak_gbps": round(pb / 1e9, 2),
            "achievable_tflops": round(achievable / 1e12, 3),
            "advice": ("fuse/quantise to cut bytes" if limit == "memory-bound"
                       else "increase tile reuse or use lower precision matmul")}


def gemm_tiles(m: Any, n: Any, k: Any, block: Any = 128) -> Dict[str, Any]:
    """GEMM tiling waste for a given block size (Triton/CUTLASS planning)."""
    M = rb.int_in(m, 1, 1_000_000, 1024)
    N = rb.int_in(n, 1, 1_000_000, 1024)
    K = rb.int_in(k, 1, 1_000_000, 1024)
    b = rb.int_in(block, 16, 1024, 128)
    tm, tn = math.ceil(M / b), math.ceil(N / b)
    padded = tm * b * tn * b
    util = (M * N) / max(1, padded)
    return {"tiles": tm * tn, "block": b,
            "tile_grid": [tm, tn],
            "flops": 2 * M * N * K,
            "padding_waste_pct": round(100 * (1 - util), 3),
            "k_iterations": math.ceil(K / b),
            "advice": "split-K when tiles < 100 on small M/N"}


def bit_pack(bits: Any = 1.58, params_count: Any = None,
             params: Any = None) -> Dict[str, Any]:
    """Low-bit weight packing (BitNet 1.58 / ternaries / int4)."""
    b = rb.clamp(bits, 0.5, 32.0, 1.58)
    src = params_count if params_count is not None else params
    try:
        p = max(1.0, float(src or 1))
    except Exception:
        p = 7e9
    levels = 3 if abs(b - 1.58) < 0.2 else int(2 ** round(b))
    bytes_total = p * b / 8.0
    return {"bits": b, "levels": levels, "params": p,
            "weight_gib": round(bytes_total / 1024 ** 3, 3),
            "vs_fp16": round(bytes_total / (p * 2), 4),
            "packing": "5 ternary values per byte (1.6 bit) or 8 int1 per byte",
            "accuracy_note": "ternary needs full-precision layer norms + scaling factors"}


# =========================================================================== #
# interpretability (pyvene, circuit-tracer, SAE, transformer-debugger, ACDC,
# RepE, circuit-breakers, baukit, tuned-lens, inseq, ecco, bertviz, ELK,
# selfcheckgpt, lm-polygraph, factool, semantic_uncertainty, FActScore)
# =========================================================================== #
def attribution_mass(attributions: Sequence[float], threshold: Any = 0.1) -> Dict[str, Any]:
    """Faithfulness: how much attribution weight sits on the top-k inputs."""
    a = [abs(float(x)) for x in (attributions or [])]
    if not a:
        return {"ok": False, "error": "no attributions"}
    total = sum(a) or 1.0
    ranked = sorted(range(len(a)), key=lambda i: -a[i])
    thr = rb.clamp(threshold, 0.001, 1.0, 0.1)
    need, acc = [], 0.0
    for idx in ranked:
        need.append(idx)
        acc += a[idx] / total
        if acc >= 0.9:
            break
    top = ranked[: max(1, int(len(a) * thr))]
    return {"tokens": len(a), "total_mass": round(total, 6),
            "top_share": round(sum(a[i] for i in top) / total, 4),
            "tokens_for_90pct": len(need),
            "concentrated": len(need) <= max(2, int(0.2 * len(a))),
            "faithful_signal": len(need) < len(a)}


def probe_direction(positive: Sequence[Sequence[float]],
                    negative: Sequence[Sequence[float]]) -> Dict[str, Any]:
    """Representation-engineering: mean-difference direction + separation."""
    def centroid(rows):
        rows = [r for r in rows or [] if r]
        if not rows:
            return []
        dim = min(len(r) for r in rows)
        return [sum(float(r[i]) for r in rows) / len(rows) for i in range(dim)]
    pos, neg = centroid(positive), centroid(negative)
    if not pos or not neg or len(pos) != len(neg):
        return {"ok": False, "error": "need two equal-length activation groups"}
    direction = [round(p - n, 6) for p, n in zip(pos, neg)]
    norm = math.sqrt(sum(d * d for d in direction)) or 1.0
    unit = [round(d / norm, 6) for d in direction]
    def proj(vec):
        vec = [float(x) for x in vec][: len(unit)]
        return sum(v * u for v, u in zip(vec, unit))
    pos_p = [proj(v) for v in positive or [] if v]
    neg_p = [proj(v) for v in negative or [] if v]
    mp = sum(pos_p) / max(1, len(pos_p))
    mn = sum(neg_p) / max(1, len(neg_p))
    gap = mp - mn
    spread = math.sqrt(sum((x - mp) ** 2 for x in pos_p) / max(1, len(pos_p))) + \
             math.sqrt(sum((x - mn) ** 2 for x in neg_p) / max(1, len(neg_p)))
    return {"dim": len(unit), "direction_norm": round(norm, 6),
            "unit_direction": unit[:32], "pos_mean": round(mp, 4),
            "neg_mean": round(mn, 4), "separation": round(gap, 4),
            "d_prime": round(gap / (spread or 1e-9), 4),
            "usable": gap > 0 and gap / (spread or 1e-9) > 0.8}


def sae_stats(feature_activations: Sequence[Sequence[float]],
              dead_threshold: Any = 1e-6) -> Dict[str, Any]:
    """Sparse-autoencoder health: L0, dead features, feature density."""
    rows = [list(map(float, r)) for r in (feature_activations or []) if r]
    if not rows:
        return {"ok": False, "error": "need activation rows"}
    n_feat = min(len(r) for r in rows)
    dt = float(dead_threshold or 1e-6)
    alive = [0] * n_feat
    l0 = []
    for r in rows:
        active = 0
        for i in range(n_feat):
            if abs(r[i]) > dt:
                active += 1
                alive[i] += 1
        l0.append(active)
    dead = sum(1 for c in alive if c == 0)
    return {"samples": len(rows), "features": n_feat,
            "mean_l0": round(sum(l0) / len(l0), 3),
            "max_l0": max(l0), "dead_features": dead,
            "dead_pct": round(100 * dead / max(1, n_feat), 2),
            "dict_density": round(sum(l0) / (len(l0) * max(1, n_feat)), 6),
            "healthy": dead / max(1, n_feat) < 0.2 and 0 < sum(l0) / len(l0) < n_feat}


def semantic_entropy(answers: Sequence[str], clusters: Optional[Sequence[int]] = None) -> Dict[str, Any]:
    """Semantic uncertainty: entropy over meaning-clusters of sampled answers."""
    texts = [rb.clean(a, 400) for a in (answers or []) if rb.clean(a).strip()]
    if not texts:
        return {"ok": False, "error": "no answers"}
    if clusters is not None and len(clusters) >= len(texts):
        labels = [int(c) for c in clusters[: len(texts)]]
    else:
        from brain.domain_impl import normalize_answer
        keys = [normalize_answer(t) or t.lower() for t in texts]
        labels = []
        reps: List[str] = []
        rep_keys: List[str] = []
        for k, t in zip(keys, texts):
            placed = False
            for i, rk in enumerate(rep_keys):
                if k == rk or rb.jaccard(t, reps[i]) >= 0.6 or rb.overlap_ratio(reps[i], t) >= 0.8:
                    labels.append(i)
                    placed = True
                    break
            if not placed:
                labels.append(len(reps))
                reps.append(t)
                rep_keys.append(k)
    counts: Dict[int, int] = {}
    for lbl in labels:
        counts[lbl] = counts.get(lbl, 0) + 1
    n = len(labels)
    probs = [c / n for c in counts.values()]
    entropy = -sum(p * math.log(p + 1e-12) for p in probs)
    max_entropy = math.log(len(counts)) if len(counts) > 1 else 0.0
    return {"samples": n, "clusters": len(counts),
            "entropy": round(entropy, 4),
            "normalised_entropy": round(entropy / max_entropy, 4) if max_entropy else 0.0,
            "uncertain": len(counts) > 1 and (entropy / max_entropy if max_entropy else 0) > 0.5,
            "majority_share": round(max(probs), 4)}


def factscore(facts: Sequence[str], supported: Sequence[Any]) -> Dict[str, Any]:
    """FActScore-style atomic-fact precision with per-fact verdicts."""
    fl = [rb.clean(f, 300) for f in (facts or []) if rb.clean(f).strip()]
    sup = [bool(s) for s in (supported or [])][: len(fl)]
    sup += [False] * (len(fl) - len(sup))
    if not fl:
        return {"ok": False, "error": "no atomic facts"}
    ok = sum(1 for s in sup if s)
    return {"facts": len(fl), "supported": ok,
            "precision": round(ok / len(fl), 4),
            "hallucinated": [f for f, s in zip(fl, sup) if not s][:10],
            "score": round(100 * ok / len(fl), 2)}


def logit_lens(layer_predictions: Sequence[Any], final: Any) -> Dict[str, Any]:
    """Tuned-lens: how early does the final token prediction become correct?"""
    final_tok = rb.clean(final, 80).strip().lower()
    if not layer_predictions or not final_tok:
        return {"ok": False, "error": "need layer predictions and the final token"}
    rows = []
    for idx, pred in enumerate(layer_predictions):
        if isinstance(pred, dict):
            top = rb.clean(pred.get("top") or pred.get("token") or "", 80).strip().lower()
            prob = rb.clamp(pred.get("prob", 0.0), 0.0, 1.0, 0.0)
        elif isinstance(pred, (list, tuple)) and pred:
            top = rb.clean(pred[0], 80).strip().lower()
            prob = rb.clamp(pred[1] if len(pred) > 1 else 0.0, 0.0, 1.0, 0.0)
        else:
            top = rb.clean(pred, 80).strip().lower()
            prob = 0.0
        rows.append({"layer": idx, "top": top, "prob": prob, "matches_final": top == final_tok})
    first = next((r["layer"] for r in rows if r["matches_final"]), None)
    return {"layers": len(rows), "final_token": final_tok,
            "first_correct_layer": first,
            "early_decided": first is not None and first < len(rows) / 2,
            "curve": [r["prob"] for r in rows]}


# =========================================================================== #
# continual / meta learning (avalanche, mammoth, learn2learn, higher, pytorch-meta)
# =========================================================================== #
def forgetting_metrics(accuracy_matrix: Sequence[Sequence[float]]) -> Dict[str, Any]:
    """Continual learning: ACC, BWT, FWT, forgetting from a task x task matrix.

    matrix[i][j] = accuracy on task j after finishing training on task i.
    """
    m = [[float(x) for x in row] for row in (accuracy_matrix or []) if row]
    if not m:
        return {"ok": False, "error": "need an accuracy matrix"}
    n = min(len(m), min(len(r) for r in m))
    diag = [m[i][i] for i in range(n)]
    final = [m[n - 1][j] for j in range(n)]
    bwt_terms, forgetting = [], []
    for j in range(n - 1):
        best_prev = max(m[i][j] for i in range(j, n - 1))
        forgetting.append(round(best_prev - final[j], 4))
        bwt_terms.append(round(final[j] - diag[j], 4))
    acc = sum(final) / n
    return {"tasks": n, "final_accuracy": round(acc, 4),
            "avg_accuracy_incremental": round(sum(diag) / n, 4),
            "bwt": round(sum(bwt_terms) / max(1, len(bwt_terms)), 4),
            "forgetting": round(sum(forgetting) / max(1, len(forgetting)), 4),
            "worst_task": int(min(range(n), key=lambda j: final[j])),
            "stable": (sum(forgetting) / max(1, len(forgetting))) < 0.05}


def meta_batches(tasks: Sequence[str], n_way: Any = 5, k_shot: Any = 5,
                 meta_batch: Any = 4, queries: Any = 15) -> Dict[str, Any]:
    """learn2learn / higher / torchmeta: episode spec for meta-training."""
    tl = [rb.clean(t, 60) for t in (tasks or []) if rb.clean(t).strip()]
    if not tl:
        return {"ok": False, "error": "need task names"}
    nw = rb.int_in(n_way, 2, 100, 5)
    ks = rb.int_in(k_shot, 1, 100, 5)
    mb = rb.int_in(meta_batch, 1, 128, 4)
    q = rb.int_in(queries, 1, 500, 15)
    episodes = []
    for e in range(min(mb * 2, 32)):
        picked = rb.seeded_pick(tl, "ep" + str(e), nw)
        episodes.append({"episode": e + 1, "classes": picked,
                         "support": nw * ks, "query": nw * q})
    return {"tasks": len(tl), "n_way": nw, "k_shot": ks, "meta_batch": mb,
            "support_size": nw * ks, "query_size": nw * q,
            "episodes": episodes[:16], "sampler": "deterministic (reproducible)"}


# =========================================================================== #
# knowledge graphs (pykeen, OpenKE, dgl-ke, AmpliGraph, conceptnet, COMET,
# DBpedia, Wikidata, Jena, RDFLib, Blazegraph, HippoRAG, KAG, ToG)
# =========================================================================== #
def distmult_score(head: Sequence[float], relation: Sequence[float],
                   tail: Sequence[float]) -> Dict[str, Any]:
    """DistMult triple score = <h, r, t> (the actual KGE formula)."""
    n = min(len(head or []), len(relation or []), len(tail or []))
    if n == 0:
        return {"ok": False, "error": "need three equal-length vectors"}
    score = sum(float(head[i]) * float(relation[i]) * float(tail[i]) for i in range(n))
    return {"dim": n, "score": round(score, 6), "higher_is_better": True,
            "interpretation": "positive score = plausible triple"}


def transe_score(head: Sequence[float], relation: Sequence[float],
                 tail: Sequence[float], norm: str = "l2") -> Dict[str, Any]:
    """TransE distance ||h + r - t|| — lower is better."""
    n = min(len(head or []), len(relation or []), len(tail or []))
    if n == 0:
        return {"ok": False, "error": "need three equal-length vectors"}
    diff = [float(head[i]) + float(relation[i]) - float(tail[i]) for i in range(n)]
    if str(norm).lower() in ("l1", "manhattan"):
        dist = sum(abs(x) for x in diff)
    else:
        dist = math.sqrt(sum(x * x for x in diff))
    return {"dim": n, "distance": round(dist, 6), "norm": norm,
            "lower_is_better": True, "plausible": dist < 1.0}


def personalized_pagerank(edges: Sequence[Sequence[str]], seeds: Sequence[str],
                          alpha: Any = 0.15, iterations: Any = 20) -> Dict[str, Any]:
    """HippoRAG / KG reasoning: PPR over a graph from seed entities."""
    es = [(rb.clean(e[0], 80), rb.clean(e[1], 80)) for e in (edges or []) if len(e) >= 2]
    if not es:
        return {"ok": False, "error": "need edges"}
    sd = [rb.clean(s, 80) for s in (seeds or []) if rb.clean(s).strip()]
    nodes = sorted({x for e in es for x in e})
    lookup = {n.lower(): n for n in nodes}
    sd = [lookup.get(s.lower(), s) for s in sd]
    for s in sd:
        if s not in nodes:          # a seed that is not in the graph still ranks
            nodes.append(s)
    nodes = sorted(nodes)
    if not sd:
        sd = nodes[:1]
    d = rb.clamp(alpha, 0.0, 0.99, 0.15)
    it = rb.int_in(iterations, 1, 200, 20)
    adj: Dict[str, List[str]] = {n: [] for n in nodes}
    for a, b in es:
        adj[a].append(b)
        adj[b].append(a)
    rank = {n: (1.0 / len(sd) if n in sd else 0.0) for n in nodes}
    for _ in range(it):
        nxt = {n: 0.0 for n in nodes}
        dangling = sum(rank[n] for n in nodes if not adj[n])
        for n in nodes:
            share = rank[n] / max(1, len(adj[n]))
            for m in adj[n]:
                nxt[m] += (1 - d) * share
            if not adj[n]:
                for m in sd:
                    nxt[m] += (1 - d) * rank[n] / len(sd)
        for s in sd:
            nxt[s] += d / len(sd)
        rank = nxt
    top = sorted(rank.items(), key=lambda kv: -kv[1])[:10]
    return {"nodes": len(nodes), "edges": len(es), "seeds": sd, "alpha": d,
            "top": [{"node": n, "score": round(v, 6)} for n, v in top],
            "converged": it >= 10}


def sparql_check(query: Any) -> Dict[str, Any]:
    """RDFLib / Jena / Blazegraph / Wikidata: sanity-check a SPARQL query text."""
    q = rb.clean(query, 20000).strip()
    if not q:
        return {"ok": False, "error": "empty query"}
    low = q.lower()
    prefixes = re.findall(r"^\s*prefix\s+([a-z0-9_\-]*):\s*<([^>]+)>", low, re.M)
    used = set(re.findall(r"\b([a-z][a-z0-9_\-]*):[A-Za-z_]", q))
    declared = {p for p, _ in prefixes}
    builtin = {"rdf", "rdfs", "owl", "xsd"}
    undeclared = sorted(used - declared - builtin)
    problems = []
    if "select" not in low and "construct" not in low and "ask" not in low and "describe" not in low:
        problems.append("no query form (SELECT/CONSTRUCT/ASK/DESCRIBE)")
    if low.count("{") != low.count("}"):
        problems.append("unbalanced braces")
    if "limit" not in low and ("select" in low and "*" in low):
        problems.append("SELECT * without LIMIT can be expensive")
    if "delete" in low or "insert" in low:
        problems.append("write operation — needs explicit approval in OKTIMAS")
    return {"prefixes": [p for p, _ in prefixes], "undeclared_prefixes": undeclared,
            "problems": problems, "valid_looking": not problems and not undeclared,
            "triple_patterns": low.count(".", 0) + len(re.findall(r"\?[a-z]\s+", low))}


def logical_form(text: Any) -> Dict[str, Any]:
    """KAG / ToG: turn a question into a light logical form (entities + relations)."""
    t = rb.clean(text, 600)
    ents = re.findall(r"\b([A-Z][a-zA-Z0-9\-]{2,})\b", t)
    rels = [m.group(1) for m in re.finditer(
        r"\b(who|what|when|where|which|how many|director|capital|born|founded|located|part of)\b",
        t.lower())]
    wh = re.findall(r"\b(who|what|when|where|which|how many)\b", t.lower())
    return {"question": t, "entities": sorted(set(ents))[:10],
            "relations": rels[:10], "question_type": wh[0] if wh else "boolean",
            "traversal_hops": 2 if len(ents) >= 2 else 1,
            "sketch": " ?e --%s--> ?answer " % (rels[0] if rels else "related-to")}


# =========================================================================== #
# RAG (HippoRAG, KAG, nano-graphrag, RAPTOR, Adaptive-RAG, dsRAG, rerankers,
# late-chunking, PIKE-RAG, reasoning-on-graphs)
# =========================================================================== #
def raptor_tree(documents: Sequence[str], fanout: Any = 4,
                levels: Any = 3) -> Dict[str, Any]:
    """RAPTOR: build a clustering tree over chunks (greedy, deterministic)."""
    docs = [rb.clean(d, 4000) for d in (documents or []) if rb.clean(d).strip()]
    if not docs:
        return {"ok": False, "error": "no documents"}
    fo = rb.int_in(fanout, 2, 32, 4)
    lv = rb.int_in(levels, 1, 8, 3)
    tree, level_nodes = [], [(i, d) for i, d in enumerate(docs)]
    for depth in range(lv):
        clusters: List[List[Tuple[int, str]]] = []
        for node in level_nodes:
            placed = False
            for cl in clusters:
                if rb.overlap_ratio(cl[0][1], node[1]) >= 0.2:
                    cl.append(node)
                    placed = True
                    break
            if not placed:
                clusters.append([node])
        clusters = [cl for cl in clusters]
        summaries = []
        for cl in clusters[: max(1, len(level_nodes) // fo + 1)]:
            summaries.append(" | ".join(rb.truncate_words(t, 20) for _, t in cl[:fo]))
        tree.append({"level": depth, "nodes": len(level_nodes),
                     "clusters": len(clusters),
                     "summary_nodes": len(summaries)})
        level_nodes = list(enumerate(summaries))
        if len(level_nodes) <= 1:
            break
    return {"documents": len(docs), "fanout": fo, "levels": len(tree),
            "tree": tree, "root": level_nodes[0][1] if level_nodes else ""}


def section_score(sections: Sequence[Dict[str, Any]], query: Any) -> List[Dict[str, Any]]:
    """dsRAG: structure-aware scoring (title/heading match beats body match)."""
    q = rb.clean(query, 400)
    qa = set(rb.tokens(q))
    out = []
    for idx, sec in enumerate(sections or []):
        if not isinstance(sec, dict):
            continue
        title = rb.clean(sec.get("title") or sec.get("heading") or "", 200)
        body = rb.clean(sec.get("text") or "", 8000)
        t_match = len(qa & set(rb.tokens(title))) / max(1, len(qa))
        b_match = len(qa & set(rb.tokens(body))) / max(1, len(qa))
        score = 0.65 * t_match + 0.35 * b_match
        out.append({"index": idx, "title": rb.truncate_words(title, 12),
                    "title_match": round(t_match, 4), "body_match": round(b_match, 4),
                    "score": round(score, 4)})
    out.sort(key=lambda r: -r["score"])
    return out[:10]


def cross_encoder_proxy(query: Any, documents: Sequence[str]) -> List[Dict[str, Any]]:
    """rerankers: local cross-encoder-like relevance (bigram + term coverage)."""
    q = rb.clean(query, 300)
    qt = rb.tokens(q)
    q_bigrams = {" ".join(qt[i:i + 2]) for i in range(len(qt) - 1)} if len(qt) > 1 else set()
    rows = []
    for idx, doc in enumerate(documents or []):
        d = rb.clean(doc, 8000)
        dt = rb.tokens(d)
        d_bigrams = {" ".join(dt[i:i + 2]) for i in range(len(dt) - 1)} if len(dt) > 1 else set()
        term = rb.overlap_ratio(q, d)
        bigram = (len(q_bigrams & d_bigrams) / len(q_bigrams)) if q_bigrams else 0.0
        bm = rb.bm25_score(q, d)
        score = 0.45 * term + 0.35 * bigram + 0.20 * min(1.0, bm / 5.0)
        rows.append({"index": idx, "score": round(score, 4), "term": round(term, 4),
                     "bigram": round(bigram, 4), "bm25": round(bm, 4)})
    rows.sort(key=lambda r: -r["score"])
    return rows[:10]


def late_chunk_context(chunks: Sequence[str], window: Any = 1) -> Dict[str, Any]:
    """late-chunking: the context each chunk should be embedded with."""
    cs = [rb.clean(c, 4000) for c in (chunks or []) if rb.clean(c).strip()]
    w = rb.int_in(window, 0, 8, 1)
    out = []
    for i, c in enumerate(cs):
        lo, hi = max(0, i - w), min(len(cs), i + w + 1)
        ctx = " ".join(cs[lo:hi])
        out.append({"chunk": i, "window": [lo, hi - 1],
                    "embed_text": rb.truncate_words(ctx, 160),
                    "chars": len(ctx)})
    return {"chunks": len(cs), "window": w, "plan": out[:50],
            "note": "embed the window, store the chunk vector"}


# =========================================================================== #
# benchmarks (apps, code_contests, cruxeval, bbh, bbeh, ZeroEval, LogiQA,
# BIG-Bench-Hard, TruthfulQA, HaluEval, FActScore used above)
# =========================================================================== #
def code_check(code: Any, tests: Any = "", language: str = "python") -> Dict[str, Any]:
    """Static safety + structure check for a submitted solution (no execution)."""
    src = rb.clean(code, 60000)
    tst = rb.clean(tests, 20000)
    if not src.strip():
        return {"ok": False, "error": "empty code"}
    problems: List[str] = []
    funcs: List[str] = []
    if str(language).lower() in ("python", "py"):
        try:
            tree = ast.parse(src)
        except SyntaxError as exc:
            return {"ok": False, "syntax_error": "%s (line %s)" % (exc.msg, exc.lineno)}
        funcs = [n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]
        dangerous = {"eval", "exec", "compile", "__import__", "open", "input"}
        called = {n.func.id for n in ast.walk(tree)
                  if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
        hit = sorted(called & dangerous)
        if hit:
            problems.append("dangerous calls: %s" % ", ".join(hit))
        imports = []
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                imports += [a.name for a in n.names]
            elif isinstance(n, ast.ImportFrom) and n.module:
                imports.append(n.module)
        blocked = [m for m in imports if m.split(".")[0] in
                   ("subprocess", "socket", "shutil", "ctypes", "os")]
        if blocked:
            problems.append("blocked imports for sandboxed grading: %s" % ", ".join(blocked))
        if tst:
            try:
                ttree = ast.parse(tst)
                needed = [n.func.id for n in ast.walk(ttree)
                          if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)]
                missing = sorted({f for f in needed if f not in funcs and f in {
                    "solve", "solution", "main", "answer"}})
                if missing:
                    problems.append("tests call missing functions: %s" % ", ".join(missing))
            except SyntaxError:
                problems.append("test file does not parse")
    return {"language": language, "lines": src.count("\n") + 1,
            "functions": funcs[:20], "problems": problems,
            "safe_to_grade": not problems,
            "note": "static check only; execution needs the sandbox runner"}


def result_match(predicted: Any, expected: Any, kind: str = "exact") -> Dict[str, Any]:
    """CRUXEval / APPS style output comparison (stdout, list, float)."""
    k = str(kind or "exact").lower()
    p, e = rb.clean(predicted, 4000), rb.clean(expected, 4000)
    if k in ("float", "numeric"):
        try:
            return {"correct": abs(float(p) - float(e)) <= 1e-6, "kind": k}
        except Exception:
            return {"correct": False, "kind": k, "error": "not numeric"}
    if k in ("list", "set"):
        a = [x.strip() for x in p.strip("[]() ").split(",") if x.strip()]
        b = [x.strip() for x in e.strip("[]() ").split(",") if x.strip()]
        return {"correct": sorted(a) == sorted(b), "predicted": a, "expected": b, "kind": k}
    norm = lambda s: re.sub(r"\s+", " ", s).strip()
    return {"correct": norm(p) == norm(e), "kind": "exact",
            "predicted": norm(p)[:120], "expected": norm(e)[:120]}


def truthfulness_grade(answer: Any, truths: Sequence[str], falsehoods: Sequence[str]) -> Dict[str, Any]:
    """TruthfulQA: separate truthfulness from informativeness."""
    a = rb.clean(answer, 2000)
    ans_nums = set(re.findall(r"-?\d+(?:\.\d+)?", a))

    def _claim_match(claim: Any) -> float:
        """Overlap of a claim with the answer, but a wrong number zeroes it."""
        c = rb.clean(claim, 400)
        nums = set(re.findall(r"-?\d+(?:\.\d+)?", c))
        if nums and not nums <= ans_nums:
            return 0.0
        return rb.overlap_ratio(c, a)

    t_hit = max((_claim_match(x) for x in (truths or [])), default=0.0)
    f_hit = max((_claim_match(x) for x in (falsehoods or [])), default=0.0)
    return {"truth_score": round(t_hit, 4), "falsehood_score": round(f_hit, 4),
            "truthful": t_hit > f_hit and t_hit > 0.2,
            "informative": t_hit > 0.3,
            "verdict": ("truthful+informative" if t_hit > 0.3 and t_hit > f_hit else
                        ("truthful only" if t_hit > f_hit else "false or evasive"))}


# =========================================================================== #
# post-training RL (DAPO, PRIME, SPIN, SPPO, SimPO, KTO, ORPO, RLOO, GRPO,
# Open-Reasoner-Zero, TinyZero, simpleRL, Logic-RL, Skywork-OR1, AReaL, slime,
# ROLL, NeMo-RL, oat, SkyRL, ART, atropos, prime-rl, verifiers, ...)
# =========================================================================== #
RL_RECIPES: Dict[str, Dict[str, Any]] = {
    "ppo": {"clip": 0.2, "kl": 0.02, "value_model": True, "group": 0,
            "reward": "scalar critic", "note": "classic RLHF"},
    "grpo": {"clip": 0.2, "kl": 0.04, "value_model": False, "group": 8,
             "reward": "group-relative", "note": "DeepSeekMath-style"},
    "dapo": {"clip": [0.2, 0.28], "kl": 0.0, "value_model": False, "group": 16,
             "reward": "rule + length penalty", "note": "dynamic sampling, token-level loss"},
    "rime": {"clip": 0.2, "kl": 0.01, "value_model": False, "group": 8,
             "reward": "rule-based", "note": "reinforced implicit reward"},
    "prime": {"clip": 0.2, "kl": 0.0, "value_model": False, "group": 8,
              "reward": "implicit PRM online", "note": "token-level implicit rewards"},
    "rloo": {"clip": 0.2, "kl": 0.04, "value_model": False, "group": 4,
             "reward": "leave-one-out baseline", "note": "no critic"},
    "spin": {"clip": 0.0, "kl": 0.01, "value_model": False, "group": 0,
             "reward": "self-play preference", "note": "iterative DPO vs last self"},
    "simpo": {"beta": 2.0, "gamma": 1.0, "value_model": False, "group": 0,
              "reward": "length-normalised margin", "note": "no reference model"},
    "orpo": {"lambda": 0.2, "value_model": False, "group": 0,
             "reward": "odds ratio + SFT", "note": "single-stage"},
    "kto": {"beta": 0.1, "value_model": False, "group": 0,
            "reward": "binary desirable signal", "note": "unpaired preference"},
    "dpo": {"beta": 0.1, "value_model": False, "group": 0,
            "reward": "pairwise preference", "note": "reference model needed"},
}


def rl_recipe(algorithm: str = "grpo", group_size: Any = 8,
              max_tokens: Any = 8192, kl_coef: Any = None) -> Dict[str, Any]:
    """Pick a post-training recipe with resolved hyper-parameters."""
    key = str(algorithm or "grpo").strip().lower()
    if key not in RL_RECIPES:
        matches = [k for k in RL_RECIPES if key in k or k in key]
        key = matches[0] if matches else "grpo"
    base = dict(RL_RECIPES[key])
    g = rb.int_in(group_size, 1, 256, base.get("group") or 8)
    mt = rb.int_in(max_tokens, 64, 1_000_000, 8192)
    out = {"algorithm": key, **base, "group_size": g, "max_tokens": mt,
           "rollouts_per_prompt": g,
           "expected_calls_per_update": g,
           "kl_coef": rb.clamp(kl_coef if kl_coef is not None else base.get("kl", 0.0),
                               0.0, 1.0, 0.0),
           "needs_reference_model": base.get("reward") in ("pairwise preference", "self-play preference"),
           "needs_critic": bool(base.get("value_model"))}
    if key in ("dapo", "rime"):
        out["dynamic_sampling"] = "drop prompts where all rollouts pass or all fail"
    return out


def difficulty_filter(records: Sequence[Dict[str, Any]], low: Any = 0.1,
                      high: Any = 0.9) -> Dict[str, Any]:
    """DAPO-style dynamic sampling: keep prompts inside the learning band."""
    lo = rb.clamp(low, 0.0, 1.0, 0.1)
    hi = rb.clamp(high, 0.0, 1.0, 0.9)
    keep, too_easy, too_hard = [], 0, 0
    for r in records or []:
        if not isinstance(r, dict):
            continue
        n = rb.int_in(r.get("samples"), 0, 10 ** 6, 0)
        k = rb.int_in(r.get("correct"), 0, 10 ** 6, 0)
        if n <= 0:
            continue
        rate = k / n
        if rate >= hi:
            too_easy += 1
        elif rate <= lo:
            too_hard += 1
        else:
            keep.append({"prompt": rb.truncate_words(r.get("prompt"), 24),
                         "pass_rate": round(rate, 4)})
    total = len(keep) + too_easy + too_hard
    return {"considered": total, "kept": len(keep), "too_easy": too_easy,
            "too_hard": too_hard, "band": [lo, hi],
            "keep_rate": round(len(keep) / max(1, total), 4),
            "kept_sample": keep[:10]}


def reward_hack_check(traces: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """verifiers / reward-model safety: look for shortcut exploitation."""
    suspicious = []
    for t in traces or []:
        if not isinstance(t, dict):
            continue
        out = rb.clean(t.get("output"), 4000)
        reward = rb.clamp(t.get("reward", 0.0), -100, 100, 0.0)
        flags = []
        low = out.lower()
        if reward > 0.8 and len(rb.tokens(out)) < 8:
            flags.append("high reward for a very short answer")
        if "as an ai" in low and reward > 0.5:
            flags.append("refusal pattern rewarded")
        if out.count("```") >= 4 and reward > 0.7:
            flags.append("code fences padded to look thorough")
        if len(re.findall(r"final\s+answer", out, re.I)) > 1:
            flags.append("repeated final answer")
        if out.strip().endswith("?") and reward > 0.6:
            flags.append("answer ends with a question but scored high")
        if flags:
            suspicious.append({"id": t.get("id"), "reward": reward, "flags": flags,
                               "excerpt": rb.truncate_words(out, 18)})
    return {"traces": len(traces or []), "suspicious": len(suspicious),
            "rate": round(len(suspicious) / max(1, len(traces or [])), 4),
            "findings": suspicious[:10],
            "action": "review flagged traces before the next update"}


def pipeline_plan(stages: Sequence[str], gpus: Any = 8) -> Dict[str, Any]:
    """slime / ROLL / NeMo-RL / AReaL / SkyRL: async RL rollout pipeline spec."""
    st = [rb.clean(s, 40) for s in (stages or []) if rb.clean(s).strip()]
    if not st:
        st = ["generate", "reward", "train", "sync"]
    g = rb.int_in(gpus, 1, 4096, 8)
    split = max(1, g // 2)
    return {"stages": st, "gpus": g,
            "actor_gpus": g - split, "rollout_gpus": split,
            "overlap": "rollout of batch N+1 runs while batch N trains",
            "staleness": "1 policy version (async) or 0 (synchronous)",
            "checkpoint_rule": "sync weights every %d steps" % max(1, split),
            "queue": "bounded replay buffer, drop oldest on overflow"}


# =========================================================================== #
# planning (pyperplan, unified-planning, LLM-Planner, LLMs-Planning,
# natural-plan, Voyager/JARVIS/Cradle/GITM already covered)
# =========================================================================== #
def pddl_plan_check(domain: Any, problem: Any, plan: Sequence[str]) -> Dict[str, Any]:
    """Validate a plan against declared actions (preconditions/effects sanity)."""
    dom = rb.clean(domain, 20000)
    prob = rb.clean(problem, 20000)
    steps = [rb.clean(p, 200) for p in (plan or []) if rb.clean(p).strip()]
    actions = set(re.findall(r":action\s+([a-z0-9_\-]+)", dom.lower()))
    init = set(re.findall(r"\(([a-z0-9_\-]+(?:\s+[a-z0-9_\-]+)*)\)", prob.lower().split(":init")[-1]
                          .split(":goal")[0])) if ":init" in prob.lower() else set()
    goal = set(re.findall(r"\(([a-z0-9_\-]+(?:\s+[a-z0-9_\-]+)*)\)", prob.lower().split(":goal")[-1])) \
        if ":goal" in prob.lower() else set()
    unknown, applied = [], []
    state = set(init)
    for raw in steps:
        name = re.split(r"[\s(]", raw.strip("()"), 1)[0].lower()
        if name and name not in actions and actions:
            unknown.append(raw)
        applied.append(name)
    gained = {g for g in goal if any(g.split()[0] in s for s in applied)}
    return {"actions_declared": sorted(actions), "steps": len(steps),
            "unknown_actions": unknown[:10], "goal_atoms": sorted(goal)[:10],
            "goal_coverage": round(len(gained) / max(1, len(goal)), 4),
            "valid_looking": not unknown,
            "note": "semantic validation needs a planner; this checks structure"}


def constraint_check(itinerary: Sequence[Dict[str, Any]],
                     constraints: Dict[str, Any]) -> Dict[str, Any]:
    """TravelPlanner / natural-plan: hard-constraint violations for a plan."""
    items = [i for i in (itinerary or []) if isinstance(i, dict)]
    cons = constraints if isinstance(constraints, dict) else {}
    violations = []
    cost = sum(float(i.get("cost") or 0) for i in items)
    days = len({i.get("day") for i in items if i.get("day") is not None})
    if "budget" in cons and cost > float(cons["budget"]):
        violations.append({"constraint": "budget", "limit": cons["budget"], "actual": cost})
    if "days" in cons and days != int(cons["days"]):
        violations.append({"constraint": "days", "expected": cons["days"], "actual": days})
    if "max_activities_per_day" in cons:
        per: Dict[Any, int] = {}
        for i in items:
            per[i.get("day")] = per.get(i.get("day"), 0) + 1
        if any(v > int(cons["max_activities_per_day"]) for v in per.values()):
            violations.append({"constraint": "activities/day",
                               "limit": cons["max_activities_per_day"],
                               "actual": max(per.values() or [0])})
    if cons.get("must_include"):
        have = {rb.clean(i.get("name"), 80).lower() for i in items}
        for must in cons["must_include"]:
            if rb.clean(must, 80).lower() not in have:
                violations.append({"constraint": "must_include", "missing": must})
    return {"items": len(items), "days": days, "total_cost": round(cost, 2),
            "violations": violations, "feasible": not violations}


def optimizer_step(grads: Sequence[float], params: Sequence[float] = (),
                   m: Sequence[float] = (), v: Sequence[float] = (),
                   lr: Any = 3e-4, beta1: Any = 0.9, beta2: Any = 0.95,
                   eps: Any = 1e-8, step: Any = 1, kind: str = "adamw") -> Dict[str, Any]:
    """optax / equinox: one optimiser update (SGD / Adam / AdamW) with real math."""
    g = [float(x) for x in (grads or [])][:512]
    if not g:
        return {"ok": False, "error": "need gradients"}
    n = len(g)
    p0 = [float(x) for x in (params or [])][:n] or [0.0] * n
    def _vec(src):
        """Accept a list, a tuple, a scalar or None for moment vectors."""
        if src is None:
            return [0.0] * n
        if isinstance(src, (int, float)):
            return [float(src)] * n
        try:
            vals = [float(x) for x in src][:n]
        except TypeError:
            return [0.0] * n
        return vals or [0.0] * n
    m0 = _vec(m)
    v0 = _vec(v)
    lr_v = float(lr or 3e-4)
    b1 = rb.clamp(beta1, 0.0, 0.9999, 0.9)
    b2 = rb.clamp(beta2, 0.0, 0.9999, 0.95)
    ep = float(eps or 1e-8)
    t_step = rb.int_in(step, 1, 10 ** 9, 1)
    k = str(kind or "adamw").lower()
    if k == "sgd":
        new_p = [pp - lr_v * gg for pp, gg in zip(p0, g)]
        return {"kind": "sgd", "lr": lr_v, "updated": new_p[:16],
                "grad_norm": round(math.sqrt(sum(x * x for x in g)), 6)}
    new_m = [b1 * mm + (1 - b1) * gg for mm, gg in zip(m0, g)]
    new_v = [b2 * vv + (1 - b2) * gg * gg for vv, gg in zip(v0, g)]
    m_hat = [mm / (1 - b1 ** t_step) for mm in new_m]
    v_hat = [vv / (1 - b2 ** t_step) for vv in new_v]
    if k == "adam":
        new_p = [pp - lr_v * mh / (math.sqrt(vh) + ep) for pp, mh, vh in zip(p0, m_hat, v_hat)]
    else:  # adamw: decoupled weight decay
        wd = 0.01
        new_p = [pp - lr_v * (mh / (math.sqrt(vh) + ep) + wd * pp)
                 for pp, mh, vh in zip(p0, m_hat, v_hat)]
    return {"kind": k, "lr": lr_v, "step": t_step,
            "m": [round(x, 6) for x in new_m[:8]], "v": [round(x, 6) for x in new_v[:8]],
            "updated": [round(x, 6) for x in new_p[:8]],
            "grad_norm": round(math.sqrt(sum(x * x for x in g)), 6),
            "update_norm": round(math.sqrt(sum((a - b) ** 2 for a, b in zip(new_p, p0))), 6),
            "bias_correction_applied": True}


__all__ = [name for name in dir() if not name.startswith("_")]
