"""Semantic aliases for every empire op — what a user might call it.

The router used to match task words against op *names* plus terse repo summaries,
so it only worked for the exact phrasing it was tuned on (held-out accuracy 8%).
This module gives every op a small alias vocabulary derived from what the op
actually does, so "k-anonymity", "pii table" and "privacy_check" all reach the
same op.

Nothing here executes; it is pure text used by brain.empire_repos.route_task.
"""
from __future__ import annotations

import re
from typing import Dict

# op -> extra searchable words (curated; keep them short and concrete)
OP_ALIASES: Dict[str, str] = {
    # benchmarks / grading
    "grade": "grade grading score answer correct exact numeric compare gold",
    "report": "report accuracy confidence interval ci aggregate per category summary leaderboard",
    "contamination": "contamination leakage overlap train eval benchmark dirty",
    "needle": "needle haystack long context retrieval probe position",
    "truthful": "truthfulqa truthfulness falsehood evasive honesty",
    "factscore": "atomic fact precision hallucination support citations",
    "result_match": "stdout output list float compare cruxeval",
    "code_check": "syntax ast static safety dangerous import code grade",
    # reasoning
    "plan": "plan steps loop react scaffold",
    "decompose": "decompose subtasks split plan parts",
    "score": "score evaluate thought candidate rubric value",
    "vote": "vote majority self consistency agreement",
    "reflect": "reflect lesson failure retry reflexion",
    "refine": "refine feedback edits improve draft",
    "tot": "tree of thoughts beam search explore candidates",
    "aggregate": "merge aggregate combine thoughts graph",
    # training / serving / quant
    "train_plan": "training memory flops estimate footprint optimiser activation",
    "parallel_plan": "tensor pipeline data parallel tp pp dp shard cluster",
    "capacity": "serving capacity fits kv cache batch gpu memory inference",
    "quant_plan": "quantise quantize int4 int8 bits group size weight memory",
    "sparsity": "prune sparsity wanda sparsegpt shearing structured",
    "adapter_merge": "merge adapters lora ties dare task vector",
    "lora_plan": "lora rank adapter trainable parameter budget qlora",
    "kv_plan": "kv cache context memory bytes per token serving gpu hold cache context batch memory fit serving",
    "kv_evict": "evict heavy hitter streaming attention cache budget",
    "speculative": "speculative decoding draft accept speedup medusa eagle",
    "rope": "rope scaling yarn longrope context extension",
    "moe_route": "mixture of experts moe capacity factor topk routing",
    "offload": "offload cpu gpu hot cold weights streaming",
    "optimizer_step": "adam adamw sgd momentum update gradient step",
    "curriculum": "curriculum stages schedule warmup anneal tokens",
    "arch_cost": "architecture flops linear attention recurrent conv mixer cost",
    "roofline": "roofline compute bound memory bound intensity kernel",
    "gemm_tiles": "gemm tile block matmul cutlass triton padding",
    "bit_pack": "bitnet ternary 1.58 bit packing low precision",
    "param_count": "parameter count model size config embedding experts",
    "context_budget": "context kv cache gqa mha heads budget",
    "model_card": "model card config review parameters",
    "config_review": "config hyperparameter sanity review learning rate batch",
    "lora" if False else "optimizer": "optimiser update maths",
    # data
    "dataset_audit": "dataset duplicate empty short length statistics audit",
    "filter": "filter drop short duplicate long records cleaning",
    "synthesize": "synthesize synthetic instruct prompts generation",
    "dedup": "deduplicate near duplicate jaccard cleaning",
    "dataset_mix": "dataset mixture weights shares corpus blend",
    "preference_audit": "preference pairs length bias inversion dpo data audit",
    "difficulty_filter": "difficulty pass rate band too easy too hard grpo filter",
    "reward_hack": "reward hacking shortcut exploitation suspicious traces",
    "reward_score": "reward model rubric score criteria judge",
    "rl_recipe": "rl recipe grpo dapo ppo kl clip group size training",
    "loss": "dpo loss margin preference chosen rejected beta",
    "gae": "gae advantage returns rollout gamma lambda",
    "grpo": "grpo group relative advantage clip kl",
    "pipeline": "pipeline async rollout actor trainer stages",
    "episode_stats": "episode return steps success rate statistics",
    "compare": "compare runs significance t test delta better brier calibration forecast",
    # memory / rag / kg
    "rank": "rank retrieval relevance bm25 recency importance memory",
    "temporal": "temporal decay age half life memory importance",
    "profile": "profile user facts preferences constraints memory",
    "compress": "compress context budget summary tokens",
    "chunk": "chunk split window overlap text",
    "route": "route retrieval hop adaptive single multi no retrieval",
    "cross_encode": "rerank cross encoder relevance candidate ranking",
    "late_chunk": "late chunking embedding window context",
    "raptor": "raptor tree cluster summarise hierarchical index",
    "section_score": "section heading structure aware scoring dsrag",
    "graph_extract": "entities relations knowledge graph triple extraction",
    "sparql": "sparql query rdf wikidata jena rdflib prefixes",
    "logical_form": "logical form question entity relation traversal",
    "distmult": "distmult triple score embedding knowledge graph",
    "transe": "transe distance embedding translation triple",
    "ppr": "personalised pagerank graph seed entity propagation",
    # interpretability
    "attribution": "attribution saliency faithfulness input tokens circuit",
    "probe": "probe direction representation engineering concept activation",
    "sae": "sparse autoencoder sae dead features l0 dictionary",
    "sem_entropy": "semantic entropy uncertainty clusters sampled answers",
    "logit_lens": "logit lens tuned lens layer prediction early answer layer knows next token prediction early emerge",
    "forgetting": "continual learning forgetting bwt fwt accuracy matrix",
    "meta_batches": "meta learning episode n way k shot support query",
    # science / data-science
    "privacy_check": "k anonymity privacy pii quasi identifier equivalence class publish share safe release table columns postcode age identifiers reidentification",
    "shacl_check": "shacl shapes validation min count violation rdf",
    "units_check": "unit conversion metre kilometre dimension megabytes gigabytes kilobytes bytes storage size",
    "outlier_scan": "outlier iqr z score anomaly detection",
    "dataset_card": "dataset card datasheet sections required description license splits provenance",
    "eda_report": "eda exploratory correlation numeric columns",
    "profile_table": "table profile dtype nulls unique min max mean",
    "fidelity_check": "fidelity synthetic real distribution gap",
    "kappa_check": "kappa inter annotator agreement cohen",
    "label_plan": "labelling annotators overlap precision budget",
    "synth_plan": "synthetic data generation marginal distribution strategy",
    "schema_design": "schema design graph labels indexes entities",
    "schema_map": "schema mapping source target fields",
    "vector_plan": "vector array memory chunk rows dtype",
    "dataframe_scale_plan": "dataframe memory rows columns pandas polars",
    "jit_plan": "jit numba cython compile loops speedup",
    "symbolic_solve": "solve equation symbolic root linear quadratic",
    "graph_query": "graph path query triples pattern match",
    "ontology_check": "ontology cycle orphan duplicate depth concepts",
    # secops / osint (defensive)
    "entropy_report": "entropy secret high entropy string detection",
    "ioc_extract": "ioc indicator ip domain hash extraction threat intel",
    "secret_scan": "secret secrets api keys key token credentials leaked leak detect aws log",
    "secret_rules": "secret detection rules catalogue patterns",
    "log_parse": "log parse events error rate failure generic",
    "rule_eval": "log rule evaluation contains match trigger",
    "finding_triage": "triage findings severity rank dedupe risk",
    "policy_gate": "policy gate block severity allowed thresholds",
    "sbom_plan": "sbom cyclonedx spdx components dependency inventory",
    "vuln_match": "cve advisory vulnerability match package version",
    "waf_plan": "waf rules sql injection xss crs modsecurity",
    "attack_map": "att&ck tactics techniques gaps coverage",
    "engagement_plan": "engagement authorisation rules of engagement phases",
    "detonation_plan": "sandbox detonation static dynamic malware sample",
    "scan_scope_check": "scope authorisation forbidden actions scanning",
    "dns_plan": "dns records a aaaa mx txt ns soa caa wildcard",
    "asset_enum_plan": "asset enumeration subdomain passive discovery",
    "footprint_plan": "footprint osint sources certificate transparency",
    "curl_build": "curl command http request build headers",
    "request_plan": "http request plan method headers payload timeout",
    "response_audit": "response audit status class security headers",
    "exposure_score": "exposure score risk band actions",
    "metadata_extract": "metadata exif pdf personal data extraction",
    # infra
    "slo_plan": "slo sli error budget downtime availability percent budget downtime down percent availability target error minutes",
    "throughput_plan": "throughput bandwidth window rtt mtu mbps ceiling choke",
    "crypto_plan": "crypto suite aes gcm ed25519 hash kdf",
    "tls_plan": "tls cipher suites version hsts certificate",
    "cert_plan": "certificate acme issuer renewal wildcard",
    "backup_plan": "backup copies schedule restore rpo encryption",
    "retention_policy": "retention gfs snapshots prune dedupe keep history days backups prune snapshots age",
    "rbac_check": "rbac roles permissions deny allow requirements",
    "secret": "secret policy vault identities capabilities audit",
    "check_plan": "uptime check endpoint interval timeout retries",
    "deploy_plan": "deploy rollout waves health check migration",
    "rollback_plan": "rollback revert previous release steps",
    "integrity_check": "integrity hash mismatch manifest verify",
    "funnel_analysis": "funnel conversion dropoff steps cohort",
    # finance
    "fx_convert": "fx rate currency exchange fee spread net received",
    "ledger_balance": "ledger debit credit balance out of balance",
    "risk_metrics": "var cvar drawdown volatility beta risk",
    "portfolio_opt": "portfolio weights inverse vol optimisation",
    "billing_meter": "billing usage units tier charge meter",
    "reconciliation": "reconcile bank ledger match tolerance",
    "tax_calc": "tax brackets progressive marginal effective marginal rate income net bracket progressive",
    "id_check": "identifier card iban phone validation",
    # ops
    "breaker_plan": "circuit breaker failure threshold cooldown half open",
    "bulkhead_plan": "bulkhead pool concurrency isolation overflow",
    "cache_plan": "cache namespace ttl budget invalidation",
    "cli_scaffold": "cli command args flags exit codes scaffold",
    "config_resolve": "config precedence layers provenance resolve",
    "cron_check": "cron expression next runs schedule validity",
    "log_plan": "logging streams rotation sampling redaction size",
    "queue_plan": "queue backlog workers retry dead letter",
    "rate_limit_plan": "rate limit token bucket burst refill 429",
    "retry_policy": "retry attempts backoff jitter exponential",
    "schedule_plan": "schedule jobs cron timezone overlap",
    "tui_plan": "tui screens panes keybindings layout",
    # quality
    "schema_check": "schema validation records fields errors",
    "spec_lint": "openapi spec lint naming description errors",
    "mock_from_spec": "mock example payload json schema",
    "visual_diff_check": "visual diff pixels tolerance screenshot",
    "visual_plan": "visual regression pages viewports screenshots",
    "coerce_plan": "coerce field type conversion quarantine",
    "type_map": "type map python typescript nullable",
    "quality_rules": "data quality rules not null pass rate",
    "codegen_plan": "codegen client server stubs openapi generator",
    "doc_site_plan": "docs site swagger redoc renderer",
    "snapshot_policy": "storybook snapshot baselines flake",
    # spiking / neuro
    "lif": "lif leaky integrate fire neuron membrane threshold spike",
    "spike_encode": "spike train encode rate latency ttfs",
    "stdp": "stdp plasticity potentiation depression timing",
    "sdr": "sdr sparse distributed representation bits overlap",
    "sdr_overlap": "sdr overlap similarity bits",
    "nars_truth": "nars truth frequency confidence expectation",
    "nars_revision": "nars revision evidence combine",
    "proof_state": "lean isabelle proof tactic goal hypotheses",
    "asp": "answer set programming clingo rules facts",
    "bn_structure": "bayesian network dag acyclic topological",
    "symbolic_regress": "symbolic regression equation complexity fit",
    # toolchain / code-intel
    "complexity": "cyclomatic complexity function grade",
    "loc_stats": "lines of code comment ratio language stats",
    "dup_code": "duplicate code clone blocks similarity",
    "dead_code": "dead code unused symbols entrypoints",
    "import_order": "import order stdlib third party local sorted",
    "symbol_index": "symbol index functions classes scope",
    "refs": "references find symbol definition usage",
    "ast_query": "ast query pattern matches nodes",
    "sast_scan": "sast security findings cwe os system injection risky shell calls dangerous injection merge review security",
    "spell_scan": "spelling scan typos",
    "prose_lint": "prose lint long sentences passive reading ease sentences long wording readability passive paragraph text style",
    "type_review": "type annotations coverage any strictness",
    "semver_bump": "semver bump version feat fix breaking tag",
    "release_plan": "release runbook build sign publish",
    "update_plan": "dependency update upgrade minor patch",
    "version_resolve": "version constraints range resolve pin",
    "workflow_plan": "workflow ci jobs needs parallel waves",
    "lsp_capabilities": "lsp language server capabilities",
    "path_resolve": "path resolution precedence tools runtimes",
    "pr_review": "pull request review churn risk hotspot checklist",
    "rewrite_plan": "rewrite code hunks safe apply rule",
    "rule_map": "lint rule categories mapping coverage",
    "shell_render": "prompt render shell width truncate",
    "taint_plan": "taint analysis source sink path vulnerable",
    "toolchain_plan": "toolchain activation order shims languages",
    "unused_dep": "unused dependencies manifest declared imported manifest library libraries nobody imports unused dependencies",
    "changelog": "changelog sections markdown version",
    "build_cache_plan": "build cache affected incremental inputs parallel",
    "code_search": "code docs search query lexical",
    "commit_plan": "commit plan atomic feat docs scope",
    "cycle_check": "cycle detection acyclic topological order break scheduling order dependency loop circular graph",
    "dep_graph": "dependency graph packages pinned loose conflicts",
    "lint_plan": "lint findings rules auto fix clusters",
    "history_plan": "history retention git rewrite paths size",
    "history_search": "shell history search recency frequency",
    "hook_plan": "git hooks stages duration parallel",
    "env_matrix": "environment matrix axes rows isolated",
    "format_plan": "formatting quote style violations",
    # lesson-547 domains: catalog registry + 3D reconstruction
    "catalog_search": "catalog awesome list directory index registry curated search apis products",
    "catalog_entry": "catalog entry card listing name url license tags",
    "catalog_audit": "catalog audit duplicates missing fields insecure links entries clean",
    "scene_plan": "reconstruction nerf gaussian splatting image to mesh scene plan views capture",
    "splat_budget": "gaussian splatting splats vram gpu memory budget fps level of detail nerf reconstruction",
    "camera_plan": "camera views orbit coverage fov capture ring poses trajectory",
}


def stem(word: str) -> str:
    """Very light stemmer: plurals and common verb endings (never raises)."""
    w = str(word or "").lower()
    for suf in ("ies", "es", "s", "ing", "ed", "ly", "ment", "ness"):
        if len(w) > len(suf) + 3 and w.endswith(suf):
            return w[: -len(suf)]
    return w


def op_text(op: str) -> str:
    """Searchable text for one op: its name in words plus curated aliases."""
    base = str(op or "").replace("_", " ")
    alias = OP_ALIASES.get(op, "")
    return (base + " " + alias).strip()


def tokens_of(op: str) -> set:
    words = [w for w in re.findall(r"[a-z0-9]+", op_text(op).lower()) if len(w) > 2]
    out = set()
    for w in words:
        out.add(w)
        out.add(stem(w))
    return out


__all__ = ["OP_ALIASES", "op_text", "tokens_of"]
