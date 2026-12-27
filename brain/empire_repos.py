"""Empire Repos - native integration framework for the requested-repo programme
(550 baseline anchor + every user-approved extension batch).

Every repository becomes:
  * a module  brain/empire_<slug>_integration.py   (contract below)
  * a tool    TOOLS["<slug>"] = {func: run, desc, params}
  * memory    per-repo namespace via brain.repo_bridge
  * a gate    empire_status() -> honest progress counts

Module contract (generated, checked by tests/test_empire_550.py):
    is_<slug>_available() -> bool
    <slug>_get_info() -> dict
    <slug>_memory_add(text, namespace="") -> str
    <slug>_memory_search(query, namespace="", k=3) -> list
    <slug>_run(op="demo", **kwargs) -> dict

No upstream source is copied.  Ops are OKTIMAS-native implementations over the
upstream paper/API contract; attribution lives in each module header.
"""
from __future__ import annotations

import importlib
import json
import logging
import os
import re
from functools import lru_cache
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

_LOGGER = logging.getLogger(__name__)

SPECS_FILE = Path(__file__).resolve().parent / "data" / "empire_specs.json"
MANIFEST_FILE = Path(__file__).resolve().parent / "data" / "empire_manifest.json"
def _expected_total() -> int:
    """Live count of the requested programme (anchor + approved batches)."""
    try:
        from brain import programme_canon as _canon
        return len(_canon.canonical_slugs())
    except Exception:
        return 550


EXPECTED_TOTAL = _expected_total()  # 550 baseline anchor + every user-approved
#                       extension batch (brain/programme_extensions.py); other
#                       sessions' unapproved rows stay parked in empire_extra_parked.json

# domain -> ordered default ops implemented by that domain's impl module
DOMAIN_OPS: Dict[str, List[str]] = {
    "reasoning": ["plan", "score", "vote", "reflect", "compress"],
    "agent-architecture": ["plan", "score", "vote", "reflect", "compress"],
    "self-improvement": ["islands", "mutations", "fitness_gate", "score", "compress"],
    "test-time-compute": ["plan", "score", "vote", "compress"],
    "prompt-optimization": ["prompt_score", "search_space", "evolve", "compress"],
    "post-training-rl": ["config_review", "train_plan", "loss", "dataset_audit", "grpo"],
    "data-synthesis": ["dataset_audit", "filter", "synthesize", "dedup"],
    "model-family": ["model_card", "config_review", "quant_plan", "train_plan"],
    "architecture": ["config_review", "train_plan", "quant_plan"],
    "training-systems": ["config_review", "train_plan", "parallel_plan"],
    "peft-quantization": ["lora_plan", "quant_plan", "config_review"],
    "inference-serving": ["capacity", "quant_plan", "config_review"],
    "long-context": ["long_context_probe", "chunk", "compress"],
    "memory": ["rank", "chunk", "temporal", "compress"],
    "agent-society": ["plan", "score", "vote", "episode_stats"],
    "rag-graph": ["route", "rank", "chunk", "graph_extract"],
    "knowledge-edit": ["edit_plan", "score", "config_review"],
    "planning": ["plan", "score", "config_review"],
    "rl-environment": ["episode_stats", "compare", "rollout"],
    "rl-library": ["episode_stats", "compare", "gae", "config_review"],
    "world-model": ["rollout", "mcts", "compare"],
    "neuro-symbolic": ["plan", "score", "episode_stats", "compress"],
    "interpretability": ["score", "compare", "compress"],
    "benchmark": ["grade", "report", "needle", "normalize"],
    "general": ["plan", "score", "compress"],
}

# op -> callable path inside the impl modules
OP_IMPL: Dict[str, str] = {
    # reasoning_impl
    "plan": "reasoning_impl:react_plan",
    "decompose": "reasoning_impl:decompose",
    "score": "reasoning_impl:score_thought",
    "rank": "reasoning_impl:rank_candidates",
    "vote": "reasoning_impl:majority_vote",
    "reflect": "reasoning_impl:reflect",
    "refine": "reasoning_impl:refine",
    "tot": "reasoning_impl:tot_search",
    "aggregate": "reasoning_impl:got_aggregate",
    "template": "reasoning_impl:bot_select_template",
    "relabel": "reasoning_impl:xot_multi_representation",
    "exemplars": "reasoning_impl:auto_cot_cluster",
    "discover": "reasoning_impl:self_discover",
    "star_filter": "reasoning_impl:star_filter",
    "quiet_place": "reasoning_impl:quiet_star_thoughts",
    "tool_place": "reasoning_impl:toolformer_candidates",
    "routines": "reasoning_impl:awm_extract",
    "insights": "reasoning_impl:expel_compare",
    "compress": "reasoning_impl:compress_context",
    "parse": "reasoning_impl:parse_trace",
    "program": "reasoning_impl:pot_program",
    # domain_impl
    "config_review": "domain_impl:review_config",
    "train_plan": "domain_impl:plan_training",
    "parallel_plan": "domain_impl:plan_parallelism",
    "lora_plan": "domain_impl:plan_lora",
    "quant_plan": "domain_impl:plan_quantization",
    "capacity": "domain_impl:serving_capacity",
    "dataset_audit": "domain_impl:audit_dataset",
    "filter": "domain_impl:filter_dataset",
    "synthesize": "domain_impl:synthesize_prompts",
    "dedup": "domain_impl:dedup_similar",
    "loss": "domain_impl:dpo_loss",
    "preference_audit": "domain_impl:preference_audit",
    "gae": "domain_impl:ppo_gae",
    "grpo": "domain_impl:grpo_group",
    "reward_score": "domain_impl:reward_model_score",
    "episode_stats": "domain_impl:episode_stats",
    "compare": "domain_impl:compare_runs",
    "rollout": "domain_impl:world_model_rollout",
    "mcts": "domain_impl:mcts_stats",
    "explore": "domain_impl:exploratory_bonus",
    "qd": "domain_impl:qd_archive_score",
    "grade": "domain_impl:grade_answer",
    "report": "domain_impl:benchmark_report",
    "needle": "domain_impl:needle_in_haystack",
    "normalize": "domain_impl:normalize_answer",
    "route": "domain_impl:rag_route",
    "chunk": "domain_impl:chunk_text",
    "graph_extract": "domain_impl:graph_extract",
    "temporal": "domain_impl:temporal_memory_rank",
    "prompt_score": "domain_impl:score_prompt",
    "search_space": "domain_impl:prompt_search_space",
    "evolve": "domain_impl:evolve_prompts",
    "textual_gradient": "domain_impl:textual_gradient",
    "model_card": "domain_impl:review_config",
    "long_context_probe": "domain_impl:needle_in_haystack",
    "edit_plan": "domain_impl:review_config",
    "skills": "domain_impl:skill_library_plan",
    # specialized_impl — repo-specific capability
    "tot_levels": "specialized_impl:tot_levels",
    "got_ops": "specialized_impl:got_operations",
    "lats_spec": "specialized_impl:lats_tree_spec",
    "q_values": "specialized_impl:monte_carlo_values",
    "discover_structure": "specialized_impl:self_discover_reasoning",
    "premise_chain": "specialized_impl:cumulative_paths",
    "dag": "specialized_impl:compiler_dag",
    "rewoo": "specialized_impl:rewoo_plan",
    "debate": "specialized_impl:debate_rounds",
    "moa_layers": "specialized_impl:moa_layers",
    "team_select": "specialized_impl:dylan_team",
    "routine": "specialized_impl:agent_workflow_routine",
    "trajectory_rank": "specialized_impl:synapse_relevance",
    "islands": "specialized_impl:island_evolution",
    "mutations": "specialized_impl:mutation_candidates",
    "fitness_gate": "specialized_impl:fitness_gate",
    "search_loop": "specialized_impl:search_o1_loop",
    "recurrent": "specialized_impl:recurrent_paragraphs",
    "instructions": "specialized_impl:instruction_candidates",
    "prompt_mutation": "specialized_impl:prompt_mutation",
    "curriculum": "specialized_impl:curriculum_schedule",
    "kv_plan": "specialized_impl:kv_cache_plan",
    # specialized_impl wave 2 — model surgery / inference / symbolic
    "adapter_merge": "specialized_impl:adapter_merge",
    "sparsity": "specialized_impl:sparsity_plan",
    "speculative": "specialized_impl:speculative_plan",
    "kv_evict": "specialized_impl:kv_evict",
    "rope": "specialized_impl:rope_scaling",
    "moe_route": "specialized_impl:moe_route",
    "offload": "specialized_impl:cpu_offload",
    "dataset_mix": "specialized_impl:dataset_mix",
    "contamination": "specialized_impl:contamination_check",
    "judge_calibrate": "specialized_impl:judge_calibrate",
    "env_spec": "specialized_impl:env_spec",
    "reward_shape": "specialized_impl:reward_shape",
    "bn_structure": "specialized_impl:bn_structure",
    "sdr": "specialized_impl:sdr_encode",
    "sdr_overlap": "specialized_impl:sdr_overlap",
    "nars_truth": "specialized_impl:nars_truth",
    "nars_revision": "specialized_impl:nars_revision",
    "proof_state": "specialized_impl:proof_state",
    "asp": "specialized_impl:asp_model",
    "symbolic_regress": "specialized_impl:symbolic_regress",
    "society_step": "specialized_impl:society_step",
    "profile": "specialized_impl:profile_memory",
    # specialized_impl2 — phase 2 (spiking, model families, architectures,
    # interpretability, continual/meta, KG, RAG, benchmarks, RL, planning)
    "lif": "specialized_impl2:lif_step",
    "spike_encode": "specialized_impl2:spike_encode",
    "stdp": "specialized_impl2:stdp_update",
    "param_count": "specialized_impl2:param_count",
    "context_budget": "specialized_impl2:context_budget",
    "arch_cost": "specialized_impl2:arch_cost",
    "roofline": "specialized_impl2:roofline",
    "gemm_tiles": "specialized_impl2:gemm_tiles",
    "bit_pack": "specialized_impl2:bit_pack",
    "attribution": "specialized_impl2:attribution_mass",
    "probe": "specialized_impl2:probe_direction",
    "sae": "specialized_impl2:sae_stats",
    "sem_entropy": "specialized_impl2:semantic_entropy",
    "factscore": "specialized_impl2:factscore",
    "logit_lens": "specialized_impl2:logit_lens",
    "forgetting": "specialized_impl2:forgetting_metrics",
    "meta_batches": "specialized_impl2:meta_batches",
    "distmult": "specialized_impl2:distmult_score",
    "transe": "specialized_impl2:transe_score",
    "ppr": "specialized_impl2:personalized_pagerank",
    "sparql": "specialized_impl2:sparql_check",
    "logical_form": "specialized_impl2:logical_form",
    "raptor": "specialized_impl2:raptor_tree",
    "section_score": "specialized_impl2:section_score",
    "cross_encode": "specialized_impl2:cross_encoder_proxy",
    "late_chunk": "specialized_impl2:late_chunk_context",
    "code_check": "specialized_impl2:code_check",
    "result_match": "specialized_impl2:result_match",
    "truthful": "specialized_impl2:truthfulness_grade",
    "rl_recipe": "specialized_impl2:rl_recipe",
    "difficulty_filter": "specialized_impl2:difficulty_filter",
    "reward_hack": "specialized_impl2:reward_hack_check",
    "pipeline": "specialized_impl2:pipeline_plan",
    "pddl_plan": "specialized_impl2:pddl_plan_check",
    "constraints": "specialized_impl2:constraint_check",
    "optimizer_step": "specialized_impl2:optimizer_step",
}

# op -> arg names (order matters for docs / registry params)
OP_PARAMS: Dict[str, List[str]] = {
    "plan": ["task", "max_steps", "tools"],
    "decompose": ["task", "max_parts"],
    "score": ["thought", "goal", "rubric"],
    "rank": ["candidates", "goal", "k"],
    "vote": ["answers"],
    "reflect": ["trace", "outcome", "goal"],
    "refine": ["artifact", "feedback"],
    "tot": ["candidates_by_level", "goal", "strategy", "beam"],
    "aggregate": ["thoughts", "strategy"],
    "template": ["task", "prefer"],
    "relabel": ["problem"],
    "exemplars": ["questions", "k"],
    "discover": ["task", "modules"],
    "star_filter": ["attempts", "threshold"],
    "quiet_place": ["passage", "thoughts", "k"],
    "tool_place": ["corpus", "tools"],
    "routines": ["episodes", "k"],
    "insights": ["successes", "failures"],
    "compress": ["text", "budget_words"],
    "parse": ["trace"],
    "program": ["problem", "language"],
    "config_review": ["config", "required", "numeric_ranges"],
    "train_plan": ["model_params", "tokens", "batch", "seq_len", "precision", "optim", "gpus", "gpu_memory"],
    "parallel_plan": ["model_params", "gpus", "gpu_mem", "precision"],
    "lora_plan": ["total_params", "rank", "target_modules", "hidden"],
    "quant_plan": ["model_params", "bits", "group_size", "layers", "hidden"],
    "capacity": ["model_params", "gpu_mem", "seq_len", "batch", "precision"],
    "dataset_audit": ["records", "min_chars"],
    "filter": ["records", "min_chars", "drop_duplicates", "max_chars"],
    "synthesize": ["seed_tasks", "count", "style"],
    "dedup": ["records", "threshold"],
    "loss": ["chosen_logp", "rejected_logp", "ref_chosen", "ref_rejected", "beta"],
    "preference_audit": ["pairs"],
    "gae": ["rewards", "values", "gamma", "lam"],
    "grpo": ["rewards", "clip", "kl_beta", "logp", "ref_logp"],
    "reward_score": ["response", "criteria", "weights"],
    "episode_stats": ["episodes"],
    "compare": ["baseline", "candidate"],
    "rollout": ["states", "horizon", "gamma"],
    "mcts": ["root"],
    "explore": ["counts", "total", "c"],
    "qd": ["objectives", "bins"],
    "grade": ["prediction", "gold", "kind"],
    "report": ["results", "categories"],
    "needle": ["haystack", "needle", "window"],
    "normalize": ["value"],
    "route": ["query"],
    "chunk": ["text", "size", "overlap"],
    "graph_extract": ["text", "max_nodes"],
    "temporal": ["items", "now", "half_life_days"],
    "prompt_score": ["prompt", "examples", "keywords"],
    "search_space": ["task"],
    "evolve": ["prompts", "scores", "generations"],
    "textual_gradient": ["output", "feedback"],
    "model_card": ["config", "required", "numeric_ranges"],
    "long_context_probe": ["haystack", "needle", "window"],
    "edit_plan": ["config", "required", "numeric_ranges"],
    "skills": ["goals", "skills"],
    "tot_levels": ["task", "breadth", "depth"],
    "got_ops": ["thoughts"],
    "lats_spec": ["task", "depth", "branching"],
    "q_values": ["rollout_scores", "depth_penalty"],
    "discover_structure": ["task"],
    "premise_chain": ["parts"],
    "dag": ["tasks"],
    "rewoo": ["task"],
    "debate": ["proposers", "rounds"],
    "moa_layers": ["proposers", "layers"],
    "team_select": ["task", "agents"],
    "routine": ["steps"],
    "trajectory_rank": ["state", "trajectories"],
    "islands": ["fitness", "islands", "migration"],
    "mutations": ["program", "k"],
    "fitness_gate": ["baseline", "candidate", "min_gain"],
    "search_loop": ["question", "gaps"],
    "recurrent": ["text", "paragraphs"],
    "instructions": ["task", "count"],
    "prompt_mutation": ["prompt", "k"],
    "curriculum": ["stages", "total_steps"],
    "kv_plan": ["layers", "heads", "head_dim", "seq", "batch", "precision"],
    "adapter_merge": ["adapters", "weights", "method"],
    "sparsity": ["model_params", "sparsity", "method", "layers", "hidden"],
    "speculative": ["draft_len", "accept_rate", "verify_cost"],
    "kv_evict": ["policy", "budget_tokens", "scores"],
    "rope": ["base_ctx", "factor", "method"],
    "moe_route": ["experts", "top_k", "tokens", "capacity_factor"],
    "offload": ["weights_bytes", "gpu_mem", "hot_experts"],
    "dataset_mix": ["sources"],
    "contamination": ["train_texts", "eval_texts", "threshold"],
    "judge_calibrate": ["judge_scores", "human_scores"],
    "env_spec": ["name", "actions", "obs_dim", "max_steps"],
    "reward_shape": ["components"],
    "bn_structure": ["edges", "nodes"],
    "sdr": ["value", "size", "sparsity"],
    "sdr_overlap": ["a", "b"],
    "nars_truth": ["frequency", "confidence"],
    "nars_revision": ["f1", "c1", "f2", "c2"],
    "proof_state": ["goal", "hypotheses"],
    "asp": ["rules", "facts"],
    "symbolic_regress": ["expressions", "scores"],
    "society_step": ["agents", "hour"],
    "profile": ["observations", "k"],
    # phase 2 params
    "lif": ["currents", "tau", "threshold", "reset", "dt"],
    "spike_encode": ["values", "encoding", "steps", "max_rate"],
    "stdp": ["pre_spikes", "post_spikes", "a_plus", "a_minus", "tau_plus", "tau_minus"],
    "param_count": ["config"],
    "context_budget": ["config", "seq", "batch"],
    "arch_cost": ["seq", "dim", "layers", "kind"],
    "roofline": ["flops", "bytes_moved", "peak_tflops", "peak_gbps"],
    "gemm_tiles": ["m", "n", "k", "block"],
    "bit_pack": ["bits", "params_count"],
    "attribution": ["attributions", "threshold"],
    "probe": ["positive", "negative"],
    "sae": ["feature_activations", "dead_threshold"],
    "sem_entropy": ["answers", "clusters"],
    "factscore": ["facts", "supported"],
    "logit_lens": ["layer_predictions", "final"],
    "forgetting": ["accuracy_matrix"],
    "meta_batches": ["tasks", "n_way", "k_shot", "meta_batch", "queries"],
    "distmult": ["head", "relation", "tail"],
    "transe": ["head", "relation", "tail", "norm"],
    "ppr": ["edges", "seeds", "alpha", "iterations"],
    "sparql": ["query"],
    "logical_form": ["text"],
    "raptor": ["documents", "fanout", "levels"],
    "section_score": ["sections", "query"],
    "cross_encode": ["query", "documents"],
    "late_chunk": ["chunks", "window"],
    "code_check": ["code", "tests", "language"],
    "result_match": ["predicted", "expected", "kind"],
    "truthful": ["answer", "truths", "falsehoods"],
    "rl_recipe": ["algorithm", "group_size", "max_tokens", "kl_coef"],
    "difficulty_filter": ["records", "low", "high"],
    "reward_hack": ["traces"],
    "pipeline": ["stages", "gpus"],
    "pddl_plan": ["domain", "problem", "plan"],
    "constraints": ["itinerary", "constraints"],
    "optimizer_step": ["grads", "params", "m", "v", "lr", "beta1", "beta2", "eps", "step", "kind"],
}


# --------------------------------------------------------------------------- #
# batch #221-#860 extensions (engineering domains: toolchain, code intel,
# security, infra, media, finance, math).  Merged with setdefault so an op that
# already exists in the anchor programme is never redefined — reuse, not clone.
# --------------------------------------------------------------------------- #
try:  # pragma: no cover - the merge itself is covered by tests/test_empire_batch.py
    from brain.empire_domains_221_860 import DOMAIN_OPS as _BATCH_DOMAINS
    from brain.empire_domains_221_860 import OP_IMPL as _BATCH_IMPL
    from brain.empire_domains_221_860 import OP_PARAMS as _BATCH_PARAMS

    for _domain, _ops in _BATCH_DOMAINS.items():
        DOMAIN_OPS.setdefault(_domain, list(_ops))
    for _op, _path in _BATCH_IMPL.items():
        OP_IMPL.setdefault(_op, _path)
    for _op, _params in _BATCH_PARAMS.items():
        OP_PARAMS.setdefault(_op, list(_params))
    BATCH_DOMAINS_LOADED = True
except Exception:  # noqa: BLE001 - the anchor programme must still work alone
    BATCH_DOMAINS_LOADED = False


# --------------------------------------------------------------------------- #
# batch #161-#852 extensions — Hassan's THIRD list (2026-12-06).  Merged with
# setdefault exactly like the 221-860 batch, so any op/vocabulary that already
# exists is reused instead of being redefined.
# --------------------------------------------------------------------------- #
try:  # pragma: no cover
    from brain.domains_161_852 import DOMAIN_OPS as _B161_DOMAINS
    from brain.domains_161_852 import OP_IMPL as _B161_IMPL
    from brain.domains_161_852 import OP_PARAMS as _B161_PARAMS

    for _domain, _ops in _B161_DOMAINS.items():
        DOMAIN_OPS.setdefault(_domain, list(_ops))
    for _op, _path in _B161_IMPL.items():
        OP_IMPL.setdefault(_op, _path)
    for _op, _params in _B161_PARAMS.items():
        OP_PARAMS.setdefault(_op, list(_params))
    B161_DOMAINS_LOADED = True
except Exception:  # noqa: BLE001 - the anchor programme must still work alone
    B161_DOMAINS_LOADED = False

try:  # pragma: no cover - wave 2 of the same batch (#211-#260)
    from brain.domains_211_260 import DOMAIN_OPS as _B211_DOMAINS
    from brain.domains_211_260 import OP_IMPL as _B211_IMPL
    from brain.domains_211_260 import OP_PARAMS as _B211_PARAMS

    for _domain, _ops in _B211_DOMAINS.items():
        DOMAIN_OPS.setdefault(_domain, list(_ops))
    for _op, _path in _B211_IMPL.items():
        OP_IMPL.setdefault(_op, _path)
    for _op, _params in _B211_PARAMS.items():
        OP_PARAMS.setdefault(_op, list(_params))
    B211_DOMAINS_LOADED = True
except Exception:  # noqa: BLE001
    B211_DOMAINS_LOADED = False

try:  # pragma: no cover - wave 3 of the same batch (#261-#310)
    from brain.domains_261_310 import DOMAIN_OPS as _B261_DOMAINS
    from brain.domains_261_310 import OP_IMPL as _B261_IMPL
    from brain.domains_261_310 import OP_PARAMS as _B261_PARAMS

    for _domain, _ops in _B261_DOMAINS.items():
        DOMAIN_OPS.setdefault(_domain, list(_ops))
    for _op, _path in _B261_IMPL.items():
        OP_IMPL.setdefault(_op, _path)
    for _op, _params in _B261_PARAMS.items():
        OP_PARAMS.setdefault(_op, list(_params))
    B261_DOMAINS_LOADED = True
except Exception:  # noqa: BLE001
    B261_DOMAINS_LOADED = False

try:  # pragma: no cover - wave 4 of the same batch (#311-#360)
    from brain.domains_311_360 import DOMAIN_OPS as _B311_DOMAINS
    from brain.domains_311_360 import OP_IMPL as _B311_IMPL
    from brain.domains_311_360 import OP_PARAMS as _B311_PARAMS

    for _domain, _ops in _B311_DOMAINS.items():
        DOMAIN_OPS.setdefault(_domain, list(_ops))
    for _op, _path in _B311_IMPL.items():
        OP_IMPL.setdefault(_op, _path)
    for _op, _params in _B311_PARAMS.items():
        OP_PARAMS.setdefault(_op, list(_params))
    B311_DOMAINS_LOADED = True
except Exception:  # noqa: BLE001
    B311_DOMAINS_LOADED = False

try:  # pragma: no cover - wave 5 of the same batch (#361-#410)
    from brain.domains_361_410 import DOMAIN_OPS as _B361_DOMAINS
    from brain.domains_361_410 import OP_IMPL as _B361_IMPL
    from brain.domains_361_410 import OP_PARAMS as _B361_PARAMS

    for _domain, _ops in _B361_DOMAINS.items():
        DOMAIN_OPS.setdefault(_domain, list(_ops))
    for _op, _path in _B361_IMPL.items():
        OP_IMPL.setdefault(_op, _path)
    for _op, _params in _B361_PARAMS.items():
        OP_PARAMS.setdefault(_op, list(_params))
    B361_DOMAINS_LOADED = True
except Exception:  # noqa: BLE001
    B361_DOMAINS_LOADED = False

# --------------------------------------------------------------------------- #
# Hassan's SEVENTH list (#1-#920, 2026-12-10) — scientific computing, systems,
# text/document intelligence.  Same setdefault contract: nothing earlier is
# redefined, only genuinely new domains/ops are added.
# --------------------------------------------------------------------------- #
try:  # pragma: no cover
    from brain.domains_920 import DOMAIN_OPS as _B920_DOMAINS
    from brain.domains_920 import OP_IMPL as _B920_IMPL
    from brain.domains_920 import OP_PARAMS as _B920_PARAMS

    for _domain, _ops in _B920_DOMAINS.items():
        DOMAIN_OPS.setdefault(_domain, list(_ops))
    for _op, _path in _B920_IMPL.items():
        OP_IMPL.setdefault(_op, _path)
    for _op, _params in _B920_PARAMS.items():
        OP_PARAMS.setdefault(_op, list(_params))
    B920_DOMAINS_LOADED = True
except Exception:  # noqa: BLE001 - the anchor programme must still work alone
    B920_DOMAINS_LOADED = False

try:  # pragma: no cover - wave 6 of the same batch (#411-#460)
    from brain.domains_411_460 import DOMAIN_OPS as _B411_DOMAINS
    from brain.domains_411_460 import OP_IMPL as _B411_IMPL
    from brain.domains_411_460 import OP_PARAMS as _B411_PARAMS

    for _domain, _ops in _B411_DOMAINS.items():
        DOMAIN_OPS.setdefault(_domain, list(_ops))
    for _op, _path in _B411_IMPL.items():
        OP_IMPL.setdefault(_op, _path)
    for _op, _params in _B411_PARAMS.items():
        OP_PARAMS.setdefault(_op, list(_params))
    B411_DOMAINS_LOADED = True
except Exception:  # noqa: BLE001
    B411_DOMAINS_LOADED = False

try:  # pragma: no cover - wave 7 of the same batch (#461-#510)
    from brain.domains_461_510 import DOMAIN_OPS as _B461_DOMAINS
    from brain.domains_461_510 import OP_IMPL as _B461_IMPL
    from brain.domains_461_510 import OP_PARAMS as _B461_PARAMS

    for _domain, _ops in _B461_DOMAINS.items():
        DOMAIN_OPS.setdefault(_domain, list(_ops))
    for _op, _path in _B461_IMPL.items():
        OP_IMPL.setdefault(_op, _path)
    for _op, _params in _B461_PARAMS.items():
        OP_PARAMS.setdefault(_op, list(_params))
    B461_DOMAINS_LOADED = True
except Exception:  # noqa: BLE001
    B461_DOMAINS_LOADED = False

try:  # pragma: no cover - wave 8 of the same batch (#511-#560)
    from brain.domains_511_560 import DOMAIN_OPS as _B511_DOMAINS
    from brain.domains_511_560 import OP_IMPL as _B511_IMPL
    from brain.domains_511_560 import OP_PARAMS as _B511_PARAMS

    for _domain, _ops in _B511_DOMAINS.items():
        DOMAIN_OPS.setdefault(_domain, list(_ops))
    for _op, _path in _B511_IMPL.items():
        OP_IMPL.setdefault(_op, _path)
    for _op, _params in _B511_PARAMS.items():
        OP_PARAMS.setdefault(_op, list(_params))
    B511_DOMAINS_LOADED = True
except Exception:  # noqa: BLE001
    B511_DOMAINS_LOADED = False

try:  # pragma: no cover - wave 9 of the same batch (#561-#610)
    from brain.domains_561_610 import DOMAIN_OPS as _B561_DOMAINS
    from brain.domains_561_610 import OP_IMPL as _B561_IMPL
    from brain.domains_561_610 import OP_PARAMS as _B561_PARAMS

    for _domain, _ops in _B561_DOMAINS.items():
        DOMAIN_OPS.setdefault(_domain, list(_ops))
    for _op, _path in _B561_IMPL.items():
        OP_IMPL.setdefault(_op, _path)
    for _op, _params in _B561_PARAMS.items():
        OP_PARAMS.setdefault(_op, list(_params))
    B561_DOMAINS_LOADED = True
except Exception:  # noqa: BLE001
    B561_DOMAINS_LOADED = False

try:  # pragma: no cover - waves 10-14 of the same batch (#611-#852)
    from brain.domains_611_852 import DOMAIN_OPS as _B611_DOMAINS
    from brain.domains_611_852 import OP_IMPL as _B611_IMPL
    from brain.domains_611_852 import OP_PARAMS as _B611_PARAMS

    for _domain, _ops in _B611_DOMAINS.items():
        DOMAIN_OPS.setdefault(_domain, list(_ops))
    for _op, _path in _B611_IMPL.items():
        OP_IMPL.setdefault(_op, _path)
    for _op, _params in _B611_PARAMS.items():
        OP_PARAMS.setdefault(_op, list(_params))
    B611_DOMAINS_LOADED = True
except Exception:  # noqa: BLE001
    B611_DOMAINS_LOADED = False

try:  # pragma: no cover - Hassan's fourth list (547 repos, 2026-12-06)
    from brain.empire_domains_lesson_547 import DOMAIN_OPS as _L547_DOMAINS
    from brain.empire_domains_lesson_547 import OP_IMPL as _L547_IMPL
    from brain.empire_domains_lesson_547 import OP_PARAMS as _L547_PARAMS

    for _domain, _ops in _L547_DOMAINS.items():
        DOMAIN_OPS.setdefault(_domain, list(_ops))
    for _op, _path in _L547_IMPL.items():
        OP_IMPL.setdefault(_op, _path)
    for _op, _params in _L547_PARAMS.items():
        OP_PARAMS.setdefault(_op, list(_params))
    L547_DOMAINS_LOADED = True
except Exception:  # noqa: BLE001 - earlier programme must still work alone
    L547_DOMAINS_LOADED = False

try:  # pragma: no cover - Hassan's Batch 13 list (760 repos, 2026-12-06)
    from brain.empire_domains_lesson_760 import DOMAIN_OPS as _L760_DOMAINS
    from brain.empire_domains_lesson_760 import OP_IMPL as _L760_IMPL
    from brain.empire_domains_lesson_760 import OP_PARAMS as _L760_PARAMS

    for _domain, _ops in _L760_DOMAINS.items():
        DOMAIN_OPS.setdefault(_domain, list(_ops))
    for _op, _path in _L760_IMPL.items():
        OP_IMPL.setdefault(_op, _path)
    for _op, _params in _L760_PARAMS.items():
        OP_PARAMS.setdefault(_op, list(_params))
    L760_DOMAINS_LOADED = True
except Exception:  # noqa: BLE001 - earlier programme must still work alone
    L760_DOMAINS_LOADED = False

try:  # pragma: no cover - Hassan's fifth list (948 rows, 2026-12-10)
    from brain.empire_domains_lesson_948 import DOMAIN_OPS as _L948_DOMAINS
    from brain.empire_domains_lesson_948 import OP_IMPL as _L948_IMPL
    from brain.empire_domains_lesson_948 import OP_PARAMS as _L948_PARAMS

    for _domain, _ops in _L948_DOMAINS.items():
        DOMAIN_OPS.setdefault(_domain, list(_ops))
    for _op, _path in _L948_IMPL.items():
        OP_IMPL.setdefault(_op, _path)
    for _op, _params in _L948_PARAMS.items():
        OP_PARAMS.setdefault(_op, list(_params))
    L948_DOMAINS_LOADED = True
except Exception:  # noqa: BLE001 - earlier programme must still work alone
    L948_DOMAINS_LOADED = False

try:  # pragma: no cover - Hassan's sixth list (905 rows, 2026-12-10)
    from brain.empire_domains_lesson_905 import DOMAIN_OPS as _L905_DOMAINS
    from brain.empire_domains_lesson_905 import OP_IMPL as _L905_IMPL
    from brain.empire_domains_lesson_905 import OP_PARAMS as _L905_PARAMS

    for _domain, _ops in _L905_DOMAINS.items():
        DOMAIN_OPS.setdefault(_domain, list(_ops))
    for _op, _path in _L905_IMPL.items():
        OP_IMPL.setdefault(_op, _path)
    for _op, _params in _L905_PARAMS.items():
        OP_PARAMS.setdefault(_op, list(_params))
    L905_DOMAINS_LOADED = True
except Exception:  # noqa: BLE001 - earlier programme must still work alone
    L905_DOMAINS_LOADED = False

try:  # pragma: no cover - Hassan's seventh list (650 rows, 2026-12-10)
    from brain.empire_domains_lesson_650 import DOMAIN_OPS as _L650_DOMAINS
    from brain.empire_domains_lesson_650 import OP_IMPL as _L650_IMPL
    from brain.empire_domains_lesson_650 import OP_PARAMS as _L650_PARAMS

    for _domain, _ops in _L650_DOMAINS.items():
        DOMAIN_OPS.setdefault(_domain, list(_ops))
    for _op, _path in _L650_IMPL.items():
        OP_IMPL.setdefault(_op, _path)
    for _op, _params in _L650_PARAMS.items():
        OP_PARAMS.setdefault(_op, list(_params))
    L650_DOMAINS_LOADED = True
except Exception:  # noqa: BLE001 - earlier programme must still work alone
    L650_DOMAINS_LOADED = False

try:  # pragma: no cover - Hassan's sixth list (650 docs/SDK rows, 2026-12-10)
    from brain.empire_domains_lesson_650b import DOMAIN_OPS as _L650B_DOMAINS
    from brain.empire_domains_lesson_650b import OP_IMPL as _L650B_IMPL
    from brain.empire_domains_lesson_650b import OP_PARAMS as _L650B_PARAMS

    for _domain, _ops in _L650B_DOMAINS.items():
        DOMAIN_OPS.setdefault(_domain, list(_ops))
    for _op, _path in _L650B_IMPL.items():
        OP_IMPL.setdefault(_op, _path)
    for _op, _params in _L650B_PARAMS.items():
        OP_PARAMS.setdefault(_op, list(_params))
    L650B_DOMAINS_LOADED = True
except Exception:  # noqa: BLE001 - earlier programme must still work alone
    L650B_DOMAINS_LOADED = False

try:  # pragma: no cover - Hassan's seventh list (168 agent/SDK rows, 2026-12-16)
    from brain.empire_domains_lesson_168 import DOMAIN_OPS as _L168_DOMAINS
    from brain.empire_domains_lesson_168 import OP_IMPL as _L168_IMPL
    from brain.empire_domains_lesson_168 import OP_PARAMS as _L168_PARAMS

    for _domain, _ops in _L168_DOMAINS.items():
        # 2026-12-20: an earlier batch already owns `browser-automation`, so
        # plain setdefault dropped browser_plan/browser_budget -> orphan ops.
        # Union instead: the existing ops keep their order, the 168 ops are
        # appended only if missing.
        _existing = DOMAIN_OPS.setdefault(_domain, [])
        for _op in _ops:
            if _op not in _existing:
                _existing.append(_op)
    for _op, _path in _L168_IMPL.items():
        OP_IMPL.setdefault(_op, _path)
    for _op, _params in _L168_PARAMS.items():
        OP_PARAMS.setdefault(_op, list(_params))
    L168_DOMAINS_LOADED = True
except Exception:  # noqa: BLE001 - earlier programme must still work alone
    L168_DOMAINS_LOADED = False

try:  # pragma: no cover - Hassan's eighth list (650 AI-infra rows, 2026-12-10)
    from brain.empire_domains_lesson_650c import DOMAIN_OPS as _L650C_DOMAINS
    from brain.empire_domains_lesson_650c import OP_IMPL as _L650C_IMPL
    from brain.empire_domains_lesson_650c import OP_PARAMS as _L650C_PARAMS

    for _domain, _ops in _L650C_DOMAINS.items():
        DOMAIN_OPS.setdefault(_domain, list(_ops))
    for _op, _path in _L650C_IMPL.items():
        OP_IMPL.setdefault(_op, _path)
    for _op, _params in _L650C_PARAMS.items():
        OP_PARAMS.setdefault(_op, list(_params))
    L650C_DOMAINS_LOADED = True
except Exception:  # noqa: BLE001 - earlier programme must still work alone
    L650C_DOMAINS_LOADED = False

try:  # pragma: no cover - Hassan's ninth list (650 dev-tooling rows, 2026-12-10)
    from brain.empire_domains_lesson_650d import DOMAIN_OPS as _L650D_DOMAINS
    from brain.empire_domains_lesson_650d import OP_IMPL as _L650D_IMPL
    from brain.empire_domains_lesson_650d import OP_PARAMS as _L650D_PARAMS

    for _domain, _ops in _L650D_DOMAINS.items():
        DOMAIN_OPS.setdefault(_domain, list(_ops))
    for _op, _path in _L650D_IMPL.items():
        OP_IMPL.setdefault(_op, _path)
    for _op, _params in _L650D_PARAMS.items():
        OP_PARAMS.setdefault(_op, list(_params))
    L650D_DOMAINS_LOADED = True
except Exception:  # noqa: BLE001 - earlier programme must still work alone
    L650D_DOMAINS_LOADED = False

try:  # pragma: no cover - Hassan's tenth list (650 agent/data rows, 2026-12-10)
    from brain.empire_domains_lesson_650e import DOMAIN_OPS as _L650E_DOMAINS
    from brain.empire_domains_lesson_650e import OP_IMPL as _L650E_IMPL
    from brain.empire_domains_lesson_650e import OP_PARAMS as _L650E_PARAMS

    for _domain, _ops in _L650E_DOMAINS.items():
        DOMAIN_OPS.setdefault(_domain, list(_ops))
    for _op, _path in _L650E_IMPL.items():
        OP_IMPL.setdefault(_op, _path)
    for _op, _params in _L650E_PARAMS.items():
        OP_PARAMS.setdefault(_op, list(_params))
    L650E_DOMAINS_LOADED = True
except Exception:  # noqa: BLE001 - earlier programme must still work alone
    L650E_DOMAINS_LOADED = False

try:  # pragma: no cover - Hassan's ninth list (650 learning/cloud rows, 2026-12-15)
    from brain.empire_domains_lesson_650gk import DOMAIN_OPS as _L650GK_DOMAINS
    from brain.empire_domains_lesson_650gk import OP_IMPL as _L650GK_IMPL
    from brain.empire_domains_lesson_650gk import OP_PARAMS as _L650GK_PARAMS

    for _domain, _ops in _L650GK_DOMAINS.items():
        DOMAIN_OPS.setdefault(_domain, list(_ops))
    for _op, _path in _L650GK_IMPL.items():
        OP_IMPL.setdefault(_op, _path)
    for _op, _params in _L650GK_PARAMS.items():
        OP_PARAMS.setdefault(_op, list(_params))
    L650GK_DOMAINS_LOADED = True
except Exception:  # noqa: BLE001 - earlier programme must still work alone
    L650GK_DOMAINS_LOADED = False

try:  # pragma: no cover - Hassan's thirteenth list (650 dev/document rows, 2026-12-16)
    from brain.empire_domains_lesson_650m import DOMAIN_OPS as _L650M_DOMAINS
    from brain.empire_domains_lesson_650m import OP_IMPL as _L650M_IMPL
    from brain.empire_domains_lesson_650m import OP_PARAMS as _L650M_PARAMS

    for _domain, _ops in _L650M_DOMAINS.items():
        DOMAIN_OPS.setdefault(_domain, list(_ops))
    for _op, _path in _L650M_IMPL.items():
        OP_IMPL.setdefault(_op, _path)
    for _op, _params in _L650M_PARAMS.items():
        OP_PARAMS.setdefault(_op, list(_params))
    L650M_DOMAINS_LOADED = True
except Exception:  # noqa: BLE001 - earlier programme must still work alone
    L650M_DOMAINS_LOADED = False

try:  # pragma: no cover - Hassan's 650n list (500 agent/skills/MCP rows, 2026-12-19)
    from brain.empire_domains_lesson_650n import DOMAIN_OPS as _L650N_DOMAINS
    from brain.empire_domains_lesson_650n import OP_IMPL as _L650N_IMPL
    from brain.empire_domains_lesson_650n import OP_PARAMS as _L650N_PARAMS

    for _domain, _ops in _L650N_DOMAINS.items():
        DOMAIN_OPS.setdefault(_domain, list(_ops))
    for _op, _path in _L650N_IMPL.items():
        OP_IMPL.setdefault(_op, _path)
    for _op, _params in _L650N_PARAMS.items():
        OP_PARAMS.setdefault(_op, list(_params))
    L650N_DOMAINS_LOADED = True
except Exception:  # noqa: BLE001 - earlier programme must still work alone
    L650N_DOMAINS_LOADED = False

try:  # pragma: no cover - Hassan's 164 frameworks/agents/MCP/RAG/eval list (2026-12-16)
    from brain.empire_domains_lesson_164 import DOMAIN_OPS as _L164_DOMAINS
    from brain.empire_domains_lesson_164 import OP_IMPL as _L164_IMPL
    from brain.empire_domains_lesson_164 import OP_PARAMS as _L164_PARAMS

    for _domain, _ops in _L164_DOMAINS.items():
        DOMAIN_OPS.setdefault(_domain, list(_ops))
    for _op, _path in _L164_IMPL.items():
        OP_IMPL.setdefault(_op, _path)
    for _op, _params in _L164_PARAMS.items():
        OP_PARAMS.setdefault(_op, list(_params))
    L164_DOMAINS_LOADED = True
except Exception:  # noqa: BLE001 - earlier programme must still work alone
    L164_DOMAINS_LOADED = False

try:  # pragma: no cover - Hassan's twelfth list (1000 cybersecurity rows, 2026-12-13)
    from brain.empire_domains_lesson_sec1000 import DOMAIN_OPS as _LSEC_DOMAINS
    from brain.empire_domains_lesson_sec1000 import OP_IMPL as _LSEC_IMPL
    from brain.empire_domains_lesson_sec1000 import OP_PARAMS as _LSEC_PARAMS

    for _domain, _ops in _LSEC_DOMAINS.items():
        DOMAIN_OPS.setdefault(_domain, list(_ops))
    for _op, _path in _LSEC_IMPL.items():
        OP_IMPL.setdefault(_op, _path)
    for _op, _params in _LSEC_PARAMS.items():
        OP_PARAMS.setdefault(_op, list(_params))
    LSEC1000_DOMAINS_LOADED = True
except Exception:  # noqa: BLE001 - earlier programme must still work alone
    LSEC1000_DOMAINS_LOADED = False


# --------------------------------------------------------------------------- #
# spec loading
# --------------------------------------------------------------------------- #
_SPECS: Optional[List[Dict[str, Any]]] = None


def specs() -> List[Dict[str, Any]]:
    """All programme rows (loaded once, never raises, survives a torn/bad write).

    Two writers can race (several sessions share this workspace): one session can
    rewrite `empire_specs.json` with a shorter list.  So both the live file and
    its backup are read, canonical-filtered, and the *larger* aligned result wins.
    A human-facing warning is logged whenever the backup is the better copy.
    """
    global _SPECS
    if _SPECS is not None:
        return _SPECS
    best: Optional[List[Dict[str, Any]]] = None
    best_path: Optional[Path] = None
    for path in (SPECS_FILE, SPECS_FILE.with_name("empire_specs.bak.json")):
        try:
            rows = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(rows, list) or not rows:
            continue
        filtered = _filter_canonical(rows)
        if best is None or len(filtered) > len(best):
            best, best_path = filtered, path
        if path is SPECS_FILE:
            _keep_backup(rows)
    if best is None:
        _SPECS = []
        return _SPECS
    if best_path is not SPECS_FILE:
        _LOGGER.warning("empire manifest restored from %s (%d rows)",
                        best_path.name, len(best))
    _SPECS = _overlay_licence_facts(_canon_ordered(best))
    return _SPECS


def _canon_ordered(rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Present rows in `programme_canon` order, not in file-append order.

    Several sessions append to one manifest, so the raw file order drifts every
    time someone seeds a batch (and the agent then sees tools in a random order).
    Ordering by the canonical programme makes the exposed order deterministic and
    identical to what the user asked for; rows the canon does not know stay at the
    end in their original order, and no row is ever dropped.
    """
    try:
        from brain import programme_canon as _canon
        order = {s.lower(): i for i, s in enumerate(_canon.canonical_slugs())}
    except Exception:  # noqa: BLE001 - canon optional; file order is a fine fallback
        return rows
    if not order:
        return rows
    indexed = [(order.get(str(r.get("slug", "")).lower(), len(order) + i), i, r)
               for i, r in enumerate(rows)]
    indexed.sort(key=lambda t: (t[0], t[1]))
    return [r for _pos, _i, r in indexed]


# --------------------------------------------------------------------------- #
# Licence-fact overlay (2026-12-16)
# --------------------------------------------------------------------------- #
# Kai sessions ek hi waqt `empire_specs.json` likhte hain; seeding wave kisi
# bhi waqt verified licence facts ko `unset` se overwrite kar deti hai. Sach ka
# durable record `brain/data/empire_licence_proof.json` (evidence URL ke sath)
# hai, is liye read ke waqt overlay hota hai — manifest likhne wale writer chale
# bhi rahen to agent ko sahi licence dikhta hai. Env `OKTIMAS_NO_LICENCE_OVERLAY=1`
# se band ho sakta hai.
_LICENCE_LEDGER = Path(__file__).parent / "data" / "empire_licence_proof.json"


def _overlay_licence_facts(rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    import os as _os  # local: is file ko kai sessions edit karte hain

    if _os.environ.get("OKTIMAS_NO_LICENCE_OVERLAY") == "1":
        return rows
    try:
        data = json.loads(_LICENCE_LEDGER.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001 - ledger optional
        return rows
    if not isinstance(data, dict) or not data:
        return rows
    changed = 0
    for row in rows:
        key = str(row.get("slug", "")).lower()
        rec = data.get(key)
        if not isinstance(rec, dict):
            continue
        src = str(rec.get("license_source") or "")
        if not src or src in ("none", "api-metadata", "unverified-host"):
            continue
        if str(row.get("license_source") or "") == src:
            continue
        row["license"] = rec.get("license") or row.get("license")
        row["license_verified"] = bool(rec.get("license"))
        row["license_detail"] = rec.get("license_detail") or row.get("license_detail", "")
        row["license_source"] = src
        changed += 1
    if changed:
        import sys as _sys

        if _os.environ.get("OKTIMAS_LICENCE_OVERLAY_VERBOSE") == "1":
            print("[empire] licence overlay applied to %d row(s)" % changed,
                  file=_sys.stderr)
    return rows


def _filter_canonical(rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Expose only the user's requested repos (parallel sessions may add rows).

    Wanted set = `programme_canon.canonical_set()` = immutable 550 anchor +
    user-approved extensions (programme_extensions / #221-#860 batches).
    """
    try:
        try:
            from brain import programme_canon as canon
            wanted = canon.canonical_set()
        except Exception:
            from brain.programme_canon_550 import SLUGS as _ANCHOR
            wanted = {str(s).lower() for s in _ANCHOR}
        if not wanted:
            return rows
        keep = [r for r in rows if str(r.get("slug", "")).lower() in wanted]
        return keep or rows
    except Exception:
        return rows


def _keep_backup(rows: List[Dict[str, Any]]) -> None:
    """Refresh the backup copy once per process (best effort)."""
    bak = SPECS_FILE.with_name("empire_specs.bak.json")
    try:
        if bak.exists() and bak.stat().st_size == SPECS_FILE.stat().st_size:
            return
        bak.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass


_SLUG_CLEAN = re.compile(r"[^a-z0-9]+")


@lru_cache(maxsize=20000)
def _slug_ident(override: str, raw: str) -> str:
    """Memoized core of slug_of (2026-12-20: regex x2 calls x 9.7k specs = ~1.5s boot)."""
    raw = override if override else raw
    ident = _SLUG_CLEAN.sub("_", raw.lower()).strip("_")[:60]
    if not ident or ident[0].isdigit():
        ident = "r" + ident
    return ident


def slug_of(spec: Dict[str, Any]) -> str:
    """Tool-safe identifier: owner__name lowercased, [a-z0-9_], max 60 chars.

    One identifier drives the module name, the generated function names and the
    tool key, so the module is always importable and callable by the same name.

    An explicit `module_ident` in the spec wins.  That exists because a renamed
    upstream repo can appear twice in the programme (old name from one list, new
    name from another) — e.g. `NVIDIA-NeMo/Guardrails` and
    `NVIDIA/NeMo-Guardrails` both normalise to `nvidia_nemo_guardrails`.  Without
    the override the two rows would share one module and one of them could never
    report its own slug.
    """
    override = spec.get("module_ident")
    return _slug_ident(str(override) if override else "",
                       str(spec.get("slug", "")))


def module_of(spec: Dict[str, Any]) -> str:
    return "brain.empire_" + slug_of(spec) + "_integration"


@lru_cache(maxsize=8192)
def _ops_of_key(domain: str, extra: tuple, impl_size: int) -> tuple:
    chosen: List[str] = []
    seen = set()
    # 2026-12-20: `extra` is a tuple but DOMAIN_OPS values can be list or tuple
    # (different batches append either) — normalise both sides before adding.
    domain_ops = DOMAIN_OPS.get(domain, DOMAIN_OPS.get("general")) or ()
    for op in tuple(extra or ()) + tuple(domain_ops):
        if op not in seen and op in OP_IMPL:
            seen.add(op)
            chosen.append(op)
    return tuple(chosen)


# 2026-12-20: implemented ops whose domain has no manifest row must still be
# reachable from the rows that semantically own them.  Keyed by lower slug;
# additive to each row's own extra_ops.  The binding lives in code (not just
# the manifest) because parallel sessions rewrite the manifest concurrently.
_ROW_EXTRA_OPS: Dict[str, tuple] = {
    # array-storage ops (lesson 905) — HDF5 is the one array-storage row
    "hdfgroup/hdf5": ("array_plan", "chunk_check", "array_budget"),
    # c2-framework ops (lesson sec1000 #501-505) — rows came in earlier lists
    "bc-security/empire": ("c2_opsec_plan", "c2_profile_check", "c2_channel_budget"),
    "its-a-feature/mythic": ("c2_opsec_plan", "c2_profile_check", "c2_channel_budget"),
    "havocframework/havoc": ("c2_opsec_plan", "c2_profile_check", "c2_channel_budget"),
    "cobbr/covenant": ("c2_opsec_plan", "c2_profile_check", "c2_channel_budget"),
    "powershellmafia/powersploit": ("c2_opsec_plan", "c2_profile_check", "c2_channel_budget"),
}


def ops_of(spec: Dict[str, Any]) -> List[str]:
    """Every integration ships demo + info + its domain ops (+ extras).

    2026-12-20: memoized by (domain, extra_ops, len(OP_IMPL)) — 9.7k calls were
    ~1.1s of module import time.
    """
    domain = str(spec.get("domain") or "general").lower()
    extra = tuple(spec.get("extra_ops") or ()) + _ROW_EXTRA_OPS.get(
        str(spec.get("slug", "")).lower(), ())
    chosen = _ops_of_key(domain, extra, len(OP_IMPL))
    return ["demo"] + list(chosen)


# --------------------------------------------------------------------------- #
# impl resolution (lazy, cached, failure-safe)
# --------------------------------------------------------------------------- #
_CACHE: Dict[str, Callable[..., Any]] = {}


def impl_for(op: str) -> Optional[Callable[..., Any]]:
    """Resolve an op to its implementation callable (None if unknown)."""
    path = OP_IMPL.get(op)
    if not path:
        return None
    if path in _CACHE:
        return _CACHE[path]
    mod_name, fn_name = path.split(":")
    try:
        mod = importlib.import_module("brain." + mod_name)
        fn = getattr(mod, fn_name)
    except Exception:
        fn = None
    _CACHE[path] = fn
    return fn


def _coerce(value: Any, annotation: Any, name: str = "") -> Any:
    """Best-effort conversion of a payload value to the type the op needs.

    The registry declares op params as *names* (strings in `OP_PARAMS`), so an
    agent can legitimately pass "12" where the implementation expects a number.
    Before 2026-12-18 that raised inside the op and came back as `ok: False`;
    now (a) an annotated parameter is converted to its annotation, and (b) a
    parameter whose NAME is a known numeric quantity is converted when the text
    parses.  Anything that does not parse is left untouched so the op still
    reports the real problem instead of silently faking a number.
    """
    if isinstance(value, str) and name in _NUMERIC_PARAM_NAMES:
        text = value.strip()
        try:
            number = float(text)
            return int(number) if number.is_integer() and annotation is not float else number
        except Exception:
            return value
    if annotation not in (int, float, bool, str, list, dict):
        return value
    if isinstance(value, annotation) and not (annotation is bool and isinstance(value, (int, float))):
        return value
    try:
        if annotation is bool:
            if isinstance(value, str):
                low = value.strip().lower()
                if low in ("true", "1", "yes", "on"):
                    return True
                if low in ("false", "0", "no", "off"):
                    return False
            return bool(value) if not isinstance(value, str) else value
        if annotation is int:
            return int(float(value)) if not isinstance(value, bool) else int(value)
        if annotation is float:
            return float(value)
        if annotation is str:
            return str(value)
        if annotation is list:
            if isinstance(value, str):
                parsed = json.loads(value)
                return parsed if isinstance(parsed, list) else value
            return list(value)
        if annotation is dict:
            if isinstance(value, str):
                parsed = json.loads(value)
                return parsed if isinstance(parsed, dict) else value
            return dict(value)
    except Exception:
        return value
    return value


_NUMERIC_PARAM_NAMES = {
    "count", "size", "budget", "fps", "resolution", "n", "k", "top_k", "limit",
    "depth", "width", "epochs", "samples", "tokens", "batch", "groups", "steps",
    "train_size", "eval_size", "seq_len", "hidden", "layers", "lr", "margin",
    "threshold", "alpha", "beta", "gamma", "temperature", "top_p", "repeats",
    "workers", "shards", "partitions", "replicas", "nodes", "sample_size",
    "population", "effect_size", "power", "alpha_level",
}


def run_op(spec: Dict[str, Any], op: str, **kwargs: Any) -> Dict[str, Any]:
    """Execute one op with only the params that op declares."""
    key = str(op or "demo").strip().lower()
    slug = spec.get("slug")
    if key == "demo":
        return _demo(spec)
    fn = impl_for(key)
    if fn is None:
        return {"ok": False, "slug": slug, "op": key, "error": "op not implemented",
                "ops": ops_of(spec)}
    accepted = set(OP_PARAMS.get(key, []))
    payload = {k: v for k, v in kwargs.items() if k in accepted}
    try:
        import inspect
        sig = inspect.signature(fn)
        if not any(p.kind == p.VAR_KEYWORD for p in sig.parameters.values()):
            payload = {k: v for k, v in payload.items() if k in sig.parameters}
        payload = {k: _coerce(v, sig.parameters[k].annotation if k in sig.parameters
                             else inspect.Parameter.empty, k)
                   for k, v in payload.items()}
        result = fn(**payload)
    except TypeError as exc:
        return {"ok": False, "slug": slug, "op": key, "error": "bad arguments: %s" % exc,
                "params": OP_PARAMS.get(key, [])}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "slug": slug, "op": key,
                "error": "%s: %s" % (type(exc).__name__, exc)}
    if isinstance(result, dict):
        out = {"ok": True, "slug": slug, "op": key}
        out.update(result)
        # Uniform agent-facing contract: a declined op always explains itself in
        # `error`, whichever word the implementation used (reason/note/warnings).
        if out.get("ok") is False and not out.get("error"):
            fallback = (result.get("reason") or result.get("note")
                        or "; ".join(result.get("warnings") or [])
                        or "operation declined without a reason")
            out["error"] = str(fallback)
        return out
    return {"ok": True, "slug": slug, "op": key, "result": result}


def _demo(spec: Dict[str, Any]) -> Dict[str, Any]:
    """A real, useful default call so `op=demo` is never an empty shell.

    Tries every declared op with the domain's sample payload (or no payload) and
    reports the first one that really runs.  If an op needs inputs the result is
    an explicit `needs_inputs` list plus the exact call shape — never a silent
    error disguised as a successful demo.
    """
    domain = str(spec.get("domain") or "general")
    candidates = [o for o in ops_of(spec) if o != "demo"]
    sample: Dict[str, Any] = {}
    datasets = {
        "reasoning": {"task": "Plan a three-step verification of the claim that renewable energy lowers cost."},
        "benchmark": {"prediction": "42", "gold": "42.0"},
        "rag-graph": {"query": "How does the retriever route multi-hop questions?"},
        "memory": {"items": [{"id": "m1", "text": "user prefers concise answers", "importance": 0.8, "t": 0.0}]},
        "post-training-rl": {"chosen_logp": -0.2, "rejected_logp": -0.9},
        "rl-environment": {"episodes": [{"return": 1.0, "steps": 10, "success": True}]},
        "world-model": {"states": [[0.0, 1.0], [0.2, 1.4]]},
        "dataset_audit": {"records": [{"text": "sample record long enough to pass the length check"}]},
        "optimization": {"dimensions": [{"name": "cost", "low": 1, "high": 10, "type": "float"},
                                        {"name": "latency_ms", "low": 5, "high": 50, "type": "int"},
                                        {"name": "solver", "values": ["cbc", "highs", "scip"]}],
                         "budget": 100},
        "fintech": {"currency": "USD", "amounts": [12.5, -3.2, 44.0],
                    "idempotency": ["k1", "k2", "k2"], "fields": "currency,amounts"},
        "network-privacy": {"data": '{"upstreams": "1.1.1.1", "DNSSEC": "on",'
                                    ' "blocklist": "ads", "cache": "10m"}',
                            "fields": "upstreams,DNSSEC,blocklist,cache"},
        "vpn-tunnel": {"data": '{"keys": "wg-key", "routes": "0.0.0.0/0", "MTU": "1420"}',
                       "fields": "keys,routes,MTU"},
        "secrets-privacy": {"data": '{"2fa": "on", "sync": "e2ee", "export": "off",'
                                    ' "audit": "on"}', "fields": "2fa,sync,export,audit"},
        "rust-ecosystem": {"data": '{"package": "oktimas", "dependencies": "tokio",'
                                   ' "features": "full", "edition": "2021"}',
                           "fields": "package,dependencies,features,edition"},
        "go-ecosystem": {"data": '{"module": "oktimas", "deps": "gin", "flags": "port",'
                                 ' "logging": "slog", "graceful shutdown": "on"}',
                         "fields": "module,deps,flags,logging"},
        "ui-components": {"data": '{"props": "typed", "keyboard": "on", "contrast": "4.6",'
                                  ' "focus": "visible", "ssr": "on"}',
                          "fields": "props,keyboard,contrast,focus,ssr"},
        "data-viz": {"data": '{"dataset": "sales.csv", "encoding": "bar", "axes": "labelled",'
                             ' "legends": "on", "accessibility": "text"}',
                     "fields": "dataset,encoding,axes,legends,accessibility"},
        "astro-science": {"data": '{"parameters": "N=512", "units": "Mpc", "boundaries": "periodic",'
                                  ' "precision": "double", "seed": "7"}',
                          "fields": "parameters,units,boundaries,precision,seed"},
        "civic-tech": {"data": '{"vote records": "signed", "eligibility": "verified",'
                               ' "privacy": "pseudonymous", "audit trail": "on"}',
                       "fields": "vote records,eligibility,privacy,audit trail"},
        "translation-speech": {"audio_hours": 2, "rtf": 0.3, "gpu": "1xA10", "concurrency": 4},
        "travel-sports": {"nights": 6, "distance": 850, "cost per day": 90, "buffer": 15},
        "social-frontends": {"users": 500, "requests": 200000, "cache": "60m", "egress": 50},
    }
    for probe, payload in datasets.items():
        if probe in domain:
            sample = payload
            break

    first_needs: Optional[List[str]] = None
    for op in candidates:
        fn = impl_for(op)
        if fn is None:
            continue
        accepted = set(OP_PARAMS.get(op, []))
        try:
            res = fn(**{k: v for k, v in sample.items() if k in accepted})
        except TypeError:
            if first_needs is None:
                first_needs = [p for p in OP_PARAMS.get(op, []) if p not in sample]
            continue
        except Exception as exc:  # noqa: BLE001
            if first_needs is None:
                first_needs = [p for p in OP_PARAMS.get(op, []) if p not in sample]
            res = {"error": "%s: %s" % (type(exc).__name__, exc)}
            continue
        if isinstance(res, dict) and res.get("ok") is False:
            if first_needs is None:
                first_needs = [p for p in OP_PARAMS.get(op, []) if p not in sample]
            continue
        return {"ok": True, "slug": spec.get("slug"), "op": "demo", "domain": domain,
                "example_op": op, "example": res, "ops": ops_of(spec),
                "note": "this ran for real; pass your own inputs to example_op"}

    op = candidates[0] if candidates else ""
    return {"ok": True, "slug": spec.get("slug"), "op": "demo", "domain": domain,
            "example_op": op,
            "example": {"needs_inputs": first_needs or OP_PARAMS.get(op, []),
                        "call": "run(op=%r, ...)" % op},
            "ops": ops_of(spec),
            "note": "every op of this integration needs inputs — the call shape is shown"}


# --------------------------------------------------------------------------- #
# tool builders
# --------------------------------------------------------------------------- #
_TOOL_CACHE: Dict[str, Dict[str, Any]] = {}


def tool_spec_for(spec: Dict[str, Any]) -> Dict[str, Any]:
    """Tool-registry entry for one repo (built lazily, cached)."""
    slug = slug_of(spec)
    if slug in _TOOL_CACHE:
        return _TOOL_CACHE[slug]
    ops = ops_of(spec)
    name = spec.get("name", slug)
    lic = spec.get("license", "unverified")
    domain = spec.get("domain", "")
    desc = ("%s (%s) [%s/%s] — %s ops: %s." % (
        name, lic, spec.get("num", "?"), len(specs()), domain, " | ".join(ops)))
    entry = {"func": _make_dispatcher(slug), "desc": desc[:1000],
             "params": ["op"] + _union_params(ops)}
    _TOOL_CACHE[slug] = entry
    return entry


@lru_cache(maxsize=8192)
def _union_params_key(ops: tuple) -> tuple:
    seen: List[str] = []
    seen_set = set()
    for op in ops:
        if op == "demo":
            continue
        for p in OP_PARAMS.get(op, []):
            if p not in seen_set:
                seen_set.add(p)
                seen.append(p)
    return tuple(seen[:12])


def _union_params(ops: List[str], limit: int = 12) -> List[str]:
    """Every op's arg names, in op order — warna agent ke paas sirf pehle op
    ke params aate hain aur baqi ops (plan/score/vote...) call hi nahi ho
    sakte kyunke unke args declare hi nahi thay.

    2026-12-20: memoized by op tuple (9.7k calls were ~1.2s of boot)."""
    joined = _union_params_key(tuple(ops))
    return list(joined[:limit])


def _make_dispatcher(slug: str) -> Callable[..., Dict[str, Any]]:
    """One shared dispatcher per repo slug (cheap, lazy spec lookup)."""
    fn = _DISPATCHERS.get(slug)
    if fn is not None:
        return fn

    def _tool(op: str = "demo", **kwargs: Any) -> Dict[str, Any]:
        spec = _BY_SLUG.get(slug)
        if spec is None:
            return {"ok": False, "slug": slug, "error": "slug not in manifest"}
        return run_op(spec, op, **kwargs)

    _tool.__name__ = "empire_" + slug
    _DISPATCHERS[slug] = _tool
    return _tool


_BY_SLUG: Dict[str, Dict[str, Any]] = {}
_DISPATCHERS: Dict[str, Callable[..., Dict[str, Any]]] = {}


def tools() -> Dict[str, Dict[str, Any]]:
    """All repo tool entries (no module is imported to build them).

    Keys are namespaced `empire_<slug>` so an existing tool with a similar
    short name (e.g. `nvidia_cosmos` from another wave) is never shadowed.
    """
    out: Dict[str, Dict[str, Any]] = {}
    for spec in specs():
        key = slug_of(spec)
        if key:
            _BY_SLUG[key] = spec
            out["empire_" + key] = tool_spec_for(spec)
    out["empire_route"] = {
        "func": route_task,
        "desc": (f"Route a task to the right repo integration among the {EXPECTED_TOTAL}: returns "
                 "ranked repos + the op to call. Deterministic lexical + intent matching."),
        "params": ["task", "k", "domain"],
    }
    out["empire_catalog"] = {
        "func": empire_catalog,
        "desc": (f"Browse the {EXPECTED_TOTAL}-repo programme: domains, repos with ops, or the op "
                 "vocabulary with usage counts."),
        "params": ["op", "limit"],
    }
    out["empire_plan"] = {
        "func": empire_plan,
        "desc": ("Plan a task as a multi-repo pipeline: ordered steps, each with a real "
                 "empire repo + op (rag_eval, train_review, quant_serving, alignment, ...)."),
        "params": ["task", "max_steps"],
    }
    out["empire_status"] = {
        "func": empire_status,
        "desc": (f"Empire {EXPECTED_TOTAL}-repo integration tracker: how many repos are live, "
                 "which modules exist, ops per repo, and honest gaps."),
        "params": ["op", "limit"],
    }
    try:  # batch #221-#860 tracker (the user's second list, 640 repos)
        from brain.user_batch_221_860 import tool_user_batch
        out["empire_batch"] = {
            "func": tool_user_batch,
            "desc": ("User list #221-#860 tracker: 640 requested repos, which were already "
                     "integrated, which are new, and the per-repo state (honest overlap audit)."),
            "params": ["op", "limit"],
        }
    except Exception:  # noqa: BLE001 - the batch tracker is optional, the programme is not
        pass
    return out


# --------------------------------------------------------------------------- #
# agent-facing router: which requested repo should handle this task?
# --------------------------------------------------------------------------- #
# intent keywords -> (op, bonus) so a task sentence maps to a concrete choice
INTENT_HINTS: Dict[str, tuple] = {
    "prompt": ("prompt_score", 1.0), "instruction": ("instructions", 0.8),
    "reason": ("plan", 0.7), "chain-of-thought": ("template", 1.0),
    "search over thoughts": ("tot", 1.0), "tree of thought": ("tot", 1.2),
    "median": ("vote", 0.6), "majority": ("vote", 0.9), "self-consistency": ("vote", 1.0),
    "reflect": ("reflect", 0.50), "refine": ("refine", 1.0),
    "retrieval": ("route", 0.9), "rag": ("route", 1.0), "rerank": ("cross_encode", 1.1),
    "chunk": ("chunk", 0.40), "embedding": ("late_chunk", 0.8),
    "knowledge graph": ("graph_extract", 1.1), "triple": ("distmult", 1.0),
    "pagerank": ("ppr", 1.1), "sparql": ("sparql", 1.2),
    "memory": ("rank", 0.9), "profile": ("profile", 1.0), "temporal": ("temporal", 0.9),
    "spiking": ("lif", 1.2), "neuron": ("lif", 1.1), "stdp": ("stdp", 1.2),
    "quantiz": ("quant_plan", 1.0), "lora": ("lora_plan", 1.1), "prune": ("sparsity", 1.1),
    "speculative": ("speculative", 1.2), "kv cache": ("kv_plan", 1.1),
    "context window": ("rope", 1.0), "moe": ("moe_route", 1.1),
    "serving": ("capacity", 1.0), "throughput": ("throughput_plan", 0.9),
    "training": ("train_plan", 1.0), "parallel": ("parallel_plan", 1.1),
    "optimizer": ("optimizer_step", 1.1), "gradient": ("optimizer_step", 0.7),
    "dataset": ("dataset_audit", 1.0), "dedup": ("dedup", 1.1), "synthetic": ("synthesize", 1.0),
    "preference": ("loss", 0.8), "dpo": ("loss", 1.2), "grpo": ("rl_recipe", 1.2), "rl": ("rl_recipe", 0.9),
    "reward": ("reward_score", 1.0), "reward hack": ("reward_hack", 1.3),
    "benchmark": ("report", 1.0), "grade": ("grade", 1.0), "evaluate": ("report", 0.8),
    "contaminat": ("contamination", 1.3), "hallucination": ("factscore", 1.0),
    "quantiz": ("quant_plan", 1.2), "evict": ("kv_evict", 1.3),
    "adapter": ("adapter_merge", 1.2), "merge adapter": ("adapter_merge", 1.3),
    "uncertainty": ("sem_entropy", 1.1), "attribution": ("attribution", 1.2),
    "probe": ("probe", 1.1), "sae": ("sae", 1.2), "logit lens": ("logit_lens", 1.2),
    "forgetting": ("forgetting", 1.2), "continual": ("forgetting", 1.0),
    "plan": ("plan", 0.25), "pddl": ("pddl_plan", 1.2), "constraint": ("constraints", 1.0),
    "world model": ("rollout", 1.0), "mcts": ("mcts", 1.1), "search tree": ("mcts", 1.0),
    "multi-agent": ("team_select", 0.9), "debate": ("debate", 1.1),
    "evolution": ("islands", 1.0), "self-improve": ("fitness_gate", 1.1),    "confidence interval": ("report", 1.3), "per-category": ("report", 1.2),
    "aggregate": ("report", 0.9), "flops": ("train_plan", 1.3),
    "training memory": ("train_plan", 1.4), "spike train": ("spike_encode", 1.4),
    "sparse autoencoder": ("sae", 1.5), "autoencoder": ("sae", 1.4),
    "dead features": ("sae", 1.5),
    "encode inputs": ("spike_encode", 1.0), "plasticity": ("stdp", 1.4),
    "spike timing": ("stdp", 1.4), "layers": ("logit_lens", 1.1),
    "preference pair": ("preference_audit", 1.4), "length bias": ("preference_audit", 1.4),
    "too-easy": ("difficulty_filter", 1.4), "too easy": ("difficulty_filter", 1.4),
    "filter prompts": ("difficulty_filter", 1.3),
}


def _route_score(spec: Dict[str, Any], task_tokens: set) -> float:
    """Lexical relevance of a repo to a task (summary + name + domain + ops)."""
    text = " ".join([str(spec.get("name", "")), str(spec.get("summary", "")),
                     str(spec.get("domain", "")).replace("-", " "),
                     " ".join(ops_of(spec)).replace("_", " "), str(spec.get("slug", ""))])
    doc = set(re.findall(r"[a-z0-9]+", text.lower()))
    if not doc or not task_tokens:
        return 0.0
    overlap = len(task_tokens & doc) / max(1, len(task_tokens))
    domain_hit = 0.25 if str(spec.get("domain", "")).replace("-", " ").lower() in " ".join(task_tokens) else 0.0
    return round(overlap + domain_hit, 4)


# task keyword -> repo/name fragments that should win even if the summary is terse
REPO_HINTS: Dict[str, tuple] = {
    "quantiz": ("gptq", "awq", "exllama", "bitnet", "optimum", "smoothquant", "llm-awq", "quip"),
    "pagerank": ("hipporag", "pyg", "dgl", "to g", "reasoning-on-graphs"),
    "contaminat": ("livebench", "simple-evals", "hle", "supergpqa", "mmlu", "ruler", "gsm-symbolic"),
    "spiking": ("nengo", "nest", "brian", "snntorch", "spikingjelly", "norse", "lava", "brainpy"),
    "speculative": ("medusa", "eagle", "lookahead", "flexllmgen"),
    "kv cache": ("h2o", "streaming-llm", "minference", "lmcache", "mooncake"),
    "curriculum": ("olmo", "pythia", "tinyl", "smollm", "t5x", "levanter"),
    "protein": ("proteinmpnn", "protenix", "rdkit", "esm"),
    "urdu": ("urduhack", "indic", "translation"),
}


def _repo_hint_bonus(spec: Dict[str, Any], text_lower: str) -> float:
    """Boost repos whose slug clearly matches a task keyword cluster."""
    slug = str(spec.get("slug", "")).lower()
    bonus = 0.0
    for phrase, fragments in REPO_HINTS.items():
        if phrase in text_lower and any(frag in slug for frag in fragments):
            bonus += 0.45
    return bonus


def _stem_tokens(text: str) -> set:
    """Task tokens plus their light stems (plural/verb endings folded)."""
    raw = {w for w in re.findall(r"[a-z0-9]+", str(text).lower()) if len(w) > 2}
    out = set(raw)
    try:
        from brain.empire_op_index import stem
        out |= {stem(w) for w in raw}
    except Exception:
        pass
    return out


def _alias_overlap(task_tokens: set, op: str) -> float:
    """How strongly the task wording matches this op's alias vocabulary (0..1.6)."""
    try:
        from brain.empire_op_index import tokens_of
        op_tokens = tokens_of(op)
    except Exception:
        op_tokens = set()
    if not op_tokens or not task_tokens:
        return 0.0
    hit = len(task_tokens & op_tokens) / max(1, len(task_tokens))
    rare = len(task_tokens & op_tokens)
    return round(min(2.0, hit * 1.9 + (0.3 if rare >= 2 else 0.0)), 4)


def route_task(task: str = "", k: int = 5, domain: str = "") -> Dict[str, Any]:
    """Pick the best repos *and op* for a task — op match dominates repo similarity.

    Deterministic: lexical scoring over op names + curated aliases + repo summary,
    with intent-phrase hints. No network, no model call.
    """
    text = str(task or "").strip()
    if not text:
        return {"ok": False, "error": "task description required",
                "example": "route_task('compare two retrieval strategies with citations')"}
    tokens = _stem_tokens(text)
    want = str(domain or "").strip().lower()
    rows = [r for r in specs() if not want or str(r.get("domain", "")).lower() == want]
    if not rows:
        return {"ok": False, "error": "no repos in domain %r" % domain,
                "domains": sorted({str(r.get("domain", "")) for r in specs()})}
    text_lower = text.lower()
    hints: Dict[str, float] = {}
    for phrase, (op, bonus) in INTENT_HINTS.items():
        if phrase in text_lower:
            hints[op] = max(hints.get(op, 0.0), bonus)
    candidates = []
    for spec in rows:
        base = _route_score(spec, tokens) + _repo_hint_bonus(spec, text_lower)
        for op in ops_of(spec)[1:]:
            score = (0.35 * base + hints.get(op, 0.0) + _alias_overlap(tokens, op)
                     + (0.15 if op.replace("_", " ") in text_lower else 0.0))
            candidates.append((round(score, 4), op, spec))
    if not candidates:
        return {"ok": False, "error": "no ops to route to"}
    candidates.sort(key=lambda c: -c[0])
    seen, routes = set(), []
    for score, op, spec in candidates:
        slug = str(spec.get("slug"))
        if slug in seen:
            continue
        seen.add(slug)
        routes.append({"slug": slug, "num": spec.get("num"), "domain": spec.get("domain"),
                       "op": op, "score": score,
                       "summary": str(spec.get("summary", ""))[:140]})
        if len(routes) >= max(1, min(int(k or 5), 25)):
            break
    top = [r for r in routes if r["score"] > 0]
    return {"ok": True, "task": text[:200], "domain_filter": want or None,
            "candidates_considered": len(rows), "matches": len(top),
            "best": top[0] if top else None, "routes": top,
            "call_hint": ("empire_%s" % slug_of(top[0])) if top else None,
            "note": "call TOOLS[call_hint](op=op, **inputs) — see INFO['ops'] for inputs"}


def empire_catalog(op: str = "domains", limit: int = 60) -> Dict[str, Any]:
    """Browse the programme: domains, repos, or the distinct op vocabulary."""
    rows = specs()
    mode = str(op or "domains").strip().lower()
    limit = max(1, min(int(limit or 60), max(1, len(rows))))
    if mode in ("domains", "domain"):
        per: Dict[str, List[str]] = {}
        for r in rows:
            per.setdefault(str(r.get("domain", "general")), []).append(str(r.get("slug")))
        return {"ok": True, "domains": {k: {"count": len(v), "examples": v[:3]}
                                        for k, v in sorted(per.items())}}
    if mode in ("ops", "op"):
        uses: Dict[str, int] = {}
        for r in rows:
            for op_name in ops_of(r):
                uses[op_name] = uses.get(op_name, 0) + 1
        top = sorted(uses.items(), key=lambda kv: -kv[1])[:limit]
        return {"ok": True, "distinct_ops": len(uses),
                "ops": [{"op": o, "repos": c} for o, c in top]}
    if mode in ("repos", "list", "all"):
        return {"ok": True, "total": len(rows),
                "repos": [{"num": r.get("num"), "slug": r.get("slug"),
                           "domain": r.get("domain"), "ops": ops_of(r)} for r in rows[:limit]]}
    return {"ok": False, "error": "op: domains | repos | ops"}


# --------------------------------------------------------------------------- #
# multi-repo pipelines: one task -> ordered steps across different repos
# --------------------------------------------------------------------------- #
PIPELINES: Dict[str, Dict[str, Any]] = {
    "rag_eval": {
        "match": ("rag", "retrieval", "multi-hop", "cite", "citations"),
        "domains": ("rag-graph",),
        "steps": [("chunk", "split the corpus into structure-aware chunks"),
                  ("route", "decide no/single/multi-hop retrieval"),
                  ("cross_encode", "rerank the retrieved candidates"),
                  ("grade", "grade each answer against the gold"),
                  ("report", "aggregate accuracy with 95% CI")],
    },
    "benchmark_run": {
        "match": ("benchmark", "eval set", "evaluate model", "accuracy"),
        "domains": ("benchmark",),
        "steps": [("contamination", "check the eval set against training data"),
                  ("grade", "grade predictions deterministically"),
                  ("report", "aggregate per-category accuracy"),
                  ("judge_calibrate", "validate any LLM judge")],
    },
    "train_review": {
        "match": ("training", "train a model", "hyperparameter", "gpu memory", "cluster"),
        "domains": ("training-systems",),
        "steps": [("config_review", "check the hyper-parameters"),
                  ("train_plan", "estimate memory and FLOPs"),
                  ("parallel_plan", "choose TP x PP x DP"),
                  ("capacity", "plan serving afterwards")],
    },
    "quant_serving": {
        "match": ("quantiz", "4-bit", "int4", "serve", "throughput", "latency"),
        "domains": ("peft-quantization",),
        "steps": [("quant_plan", "budget weight + scale bytes"),
                  ("sparsity", "prune if memory is still tight"),
                  ("kv_plan", "size the KV cache"),
                  ("capacity", "compute max batch at the target context")],
    },
    "memory_design": {
        "match": ("memory", "remember", "profile", "long-term"),
        "domains": ("memory",),
        "steps": [("profile", "extract stable user facts"),
                  ("rank", "hybrid relevance ranking"),
                  ("temporal", "apply importance decay"),
                  ("compress", "fit the context budget")],
    },
    "reasoning_loop": {
        "match": ("reason", "chain of thought", "solve the problem", "plan the steps"),
        "domains": ("reasoning",),
        "steps": [("decompose", "split the task into sub-goals"),
                  ("score", "evaluate candidate thoughts"),
                  ("vote", "self-consistency over answers"),
                  ("reflect", "turn failures into a lesson")],
    },
    "alignment": {
        "match": ("dpo", "preference", "rlhf", "reward", "alignment"),
        "domains": ("post-training-rl",),
        "steps": [("preference_audit", "audit the preference pairs"),
                  ("loss", "compute the DPO margin and loss"),
                  ("reward_hack", "scan traces for shortcuts"),
                  ("report", "compare the two runs statistically")],
    },
    "spiking_pipeline": {
        "match": ("spiking", "neuromorphic", "lif", "snn"),
        "domains": ("neuro-symbolic",),
        "steps": [("spike_encode", "encode inputs as spike trains"),
                  ("lif", "simulate the membrane dynamics"),
                  ("stdp", "apply spike-timing plasticity")],
    },
    "kg_pipeline": {
        "match": ("knowledge graph", "triple", "entity", "ontology"),
        "domains": ("rag-graph",),
        "steps": [("graph_extract", "extract entities and relations"),
                  ("distmult", "score triple plausibility"),
                  ("ppr", "rank entities from seeds"),
                  ("sparql", "validate the store query")],
    },
    "interpretability": {
        "match": ("interpret", "attribution", "circuit", "probe", "sae", "uncertainty"),
        "domains": ("interpretability",),
        "steps": [("attribution", "measure input attribution mass"),
                  ("probe", "extract a concept direction"),
                  ("logit_lens", "check how early the answer forms"),
                  ("sem_entropy", "quantify semantic uncertainty")],
    },
    "planning": {
        "match": ("pddl", "planner", "constraint", "itinerary", "schedule"),
        "domains": ("planning",),
        "steps": [("decompose", "split the goal"),
                  ("pddl_plan", "validate the action plan"),
                  ("constraints", "check hard constraints"),
                  ("dag", "schedule independent steps in parallel")],
    },
}


def _best_repo_for_op(op: str, task: str, domain_prefs: tuple = ()) -> Dict[str, Any]:
    """Pick the repo that *owns* this op best (primary op + matching domain first)."""
    rows = [r for r in specs() if op in ops_of(r)]
    if not rows:
        best = route_task(task, 1)["best"]
        return best or {}
    tokens = set(re.findall(r"[a-z0-9]+", (task or "").lower()))
    scored = []
    for spec in rows:
        ops = ops_of(spec)
        primary = op in ops[1:3]
        dom = str(spec.get("domain", ""))
        score = _route_score(spec, tokens) + _repo_hint_bonus(spec, (task or "").lower())
        score += 0.55 if primary else 0.0
        score += 0.40 if domain_prefs and dom in domain_prefs else 0.0
        scored.append((round(score, 4), spec))
    scored.sort(key=lambda pair: -pair[0])
    top = scored[0]
    return {"slug": top[1].get("slug"), "num": top[1].get("num"),
            "domain": top[1].get("domain"), "op": op, "score": top[0],
            "summary": str(top[1].get("summary", ""))[:140]}


def empire_plan(task: str = "", max_steps: int = 6) -> Dict[str, Any]:
    """Turn a task into an ordered, multi-repo pipeline with the inputs to gather.

    Deterministic: picks a known pipeline by keyword, else decomposes the task and
    routes each sub-goal through `route_task`.  Every step names a real repo and op.
    """
    text = str(task or "").strip()
    if not text:
        return {"ok": False, "error": "task required",
                "example": "empire_plan('build a RAG evaluation pipeline for multi-hop QA')"}
    low = text.lower()
    chosen = next((name for name, spec in PIPELINES.items()
                   if any(word in low for word in spec["match"])), "")
    limit = max(1, min(int(max_steps or 6), 12))
    steps: List[Dict[str, Any]] = []
    if chosen:
        prefs = tuple(PIPELINES[chosen].get("domains") or ())
        for op, why in PIPELINES[chosen]["steps"][:limit]:
            best = _best_repo_for_op(op, text, prefs)
            steps.append({"step": len(steps) + 1, "op": op, "why": why,
                          "repo": best["slug"] if best else None,
                          "tool": ("empire_%s" % slug_of(best)) if best else None,
                          "score": best["score"] if best else 0.0})
    else:
        parts = decompose_task(text, limit)
        for idx, part in enumerate(parts, 1):
            best = route_task(part, 1)["best"]
            steps.append({"step": idx, "op": best["op"] if best else "plan",
                          "why": part,
                          "repo": best["slug"] if best else None,
                          "tool": ("empire_%s" % slug_of(best)) if best else None,
                          "score": best["score"] if best else 0.0})
    repos = []
    for step in steps:
        if step["repo"] and step["repo"] not in repos:
            repos.append(step["repo"])
    return {"ok": True, "task": text[:200], "pipeline": chosen or "auto",
            "steps": steps, "repos_used": repos,
            "note": "run each step with the op's declared inputs; feed outputs forward",
            "known_pipelines": sorted(PIPELINES)}


def decompose_task(text: str, limit: int = 6) -> List[str]:
    """Bounded task split used when no known pipeline matches."""
    try:
        from brain import reasoning_impl as _ri
        parts = _ri.decompose(text, limit)
        return parts or [text]
    except Exception:
        return [text]


# --------------------------------------------------------------------------- #
# status / gates
# --------------------------------------------------------------------------- #
def empire_status(op: str = "status", limit: int = 25) -> Dict[str, Any]:
    """Progress truth: coverage, module presence, per-domain counts."""
    rows = specs()
    if not rows:
        return {"ok": False, "error": "manifest missing", "file": str(SPECS_FILE)}
    limit = max(1, min(int(limit or 25), max(1, len(rows))))
    present = missing = 0
    per_domain: Dict[str, int] = {}
    missing_rows: List[Dict[str, Any]] = []
    for spec in rows:
        per_domain[spec.get("domain", "?")] = per_domain.get(spec.get("domain", "?"), 0) + 1
        mod = module_of(spec)
        try:
            importlib.import_module(mod)
            present += 1
        except Exception:
            missing += 1
            if len(missing_rows) < limit:
                missing_rows.append({"num": spec.get("num"), "slug": spec.get("slug"),
                                     "domain": spec.get("domain"), "module": mod})
    mode = str(op or "status").strip().lower()
    if mode in ("list", "repos"):
        return {"ok": True, "total": len(rows), "limit": limit,
                "repos": [{"num": r.get("num"), "slug": r.get("slug"),
                           "domain": r.get("domain"), "ops": ops_of(r)} for r in rows[:limit]]}
    return {"ok": True, "total": len(rows), "requested_total": EXPECTED_TOTAL,
            "drift": len(rows) - EXPECTED_TOTAL,
            "modules_present": present,
            "modules_missing": missing, "coverage_pct": round(100 * present / len(rows), 2),
            "domains": dict(sorted(per_domain.items())),
            "missing_sample": missing_rows,
            "gate": "GREEN" if present == len(rows) else "PARTIAL"}


def status_text(limit: int = 12) -> str:
    s = empire_status("status", limit)
    lines = ["EMPIRE REPO INTEGRATIONS",
             "  total=%s present=%s missing=%s coverage=%s%% gate=%s" % (
                 s.get("total"), s.get("modules_present"), s.get("modules_missing"),
                 s.get("coverage_pct"), s.get("gate"))]
    for dom, count in (s.get("domains") or {}).items():
        lines.append("   %-22s %3d" % (dom, count))
    if s.get("missing_sample"):
        lines.append("  missing (first %d):" % len(s["missing_sample"]))
        for row in s["missing_sample"]:
            lines.append("   #%s %s [%s]" % (row.get("num"), row.get("slug"), row.get("domain")))
    return "\n".join(lines)


__all__ = [
    "specs", "slug_of", "module_of", "ops_of", "impl_for", "run_op",
    "route_task", "empire_catalog", "empire_plan",
    "tool_spec_for", "tools", "empire_status", "status_text",
    "DOMAIN_OPS", "OP_IMPL", "OP_PARAMS",
]
