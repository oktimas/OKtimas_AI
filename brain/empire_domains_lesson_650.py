"""Domain + op vocabulary for Hassan's seventh list (650 rows, 2026-12-10).

The earlier batches covered LLM research (550 anchor), engineering tooling
(#221-#860), learning resources (#547), media/domain stacks (#948) and the
engineering-breadth list (#905).  This list is the **practitioner stack list**:
solvers and optimisers, Rust/Go/JS ecosystems, password managers and privacy
front-ends, VPN/tunnel/DNS privacy, open-source games, music production,
component libraries, symbolic math, astro/physics, visualisation and
diagramming, personal finance and payments, travel/sports data, translation and
speech, civic tech and the modern data platform.

Design rules (identical contract to `empire_domains_lesson_948.py`):

* one auditable registry: ``DOMAINS`` -> ops with (engine, title, detail)
* ``DOMAIN_OPS`` / ``OP_IMPL`` / ``OP_PARAMS`` are derived, so an op cannot
  exist without an implementation pointer or declared parameters
* `brain/empire_repos.py` merges these with ``setdefault`` — an op name that
  already exists (``bundle_plan``, ``engine_plan``, ``opt_space`` ...) is never
  redefined, so the eight domains this list shares with earlier batches
  (optimization, js-toolchain, game-engine, music-programming, daw-audio,
  math-symbolic, data-platform, diagramming) are simply reused
* no upstream source is copied; ops run the shared native engines dispatched in
  ``brain/empire_impl_lesson_650.py``

13 new domains · 39 new ops.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

# engine -> accepted parameters (single source of truth for OP_PARAMS)
ENGINE_PARAMS: Dict[str, List[str]] = {
    "plan": ["goal", "target", "platform", "notes", "data"],
    "budget": ["count", "size", "budget", "target", "fps", "resolution"],
    "check": ["path", "data", "format", "notes", "text", "fields"],
    "matrix": ["query", "platform", "format", "language"],
    "schema": ["entity", "fields", "target"],
}

# domain -> {op: (engine, title, detail)}
DOMAINS: Dict[str, Dict[str, Tuple[str, str, List[str]]]] = {
    "rust-ecosystem": {
        "rust_crate_plan": ("plan", "Rust crate integration plan",
                            ["async runtime", "error model", "features/flags", "MSRV", "ci"]),
        "rust_feature_check": ("check", "Cargo feature/manifest check",
                               ["package", "dependencies", "features", "edition", "targets"]),
        "rust_build_budget": ("budget", "Rust build time/size budget",
                              ["crates", "codegen units", "lto", "targets"]),
    },
    "go-ecosystem": {
        "go_module_plan": ("plan", "Go module integration plan",
                           ["module path", "packages", "interfaces", "context", "release"]),
        "go_service_check": ("check", "Go service config check",
                             ["module", "deps", "flags", "logging", "graceful shutdown"]),
        "go_binary_budget": ("budget", "Go binary size/footprint budget",
                             ["packages", "deps", "cgo", "stripping"]),
    },
    "secrets-privacy": {
        "vault_plan": ("plan", "Secret store deployment plan",
                       ["threat model", "identity", "storage", "rotation", "recovery"]),
        "vault_check": ("check", "Vault/credential policy check",
                        ["2fa", "sync", "export", "audit", "sharing"]),
        "secret_rotation_budget": ("budget", "Secret rotation budget",
                                   ["accounts", "interval", "automation", "review"]),
    },
    "social-frontends": {
        "frontend_plan": ("plan", "Alternative-frontend plan",
                          ["upstream API", "instance", "caching", "rate limits", "deploy"]),
        "feed_check": ("check", "Feed/client compatibility check",
                       ["timeline", "media", "auth", "pagination", "notifications"]),
        "instance_budget": ("budget", "Instance resource budget",
                            ["users", "requests", "cache", "egress"]),
    },
    "vpn-tunnel": {
        "tunnel_plan": ("plan", "Tunnel/VPN deployment plan",
                        ["transport", "keys", "routing", "DNS", "failover"]),
        "tunnel_check": ("check", "Tunnel configuration check",
                         ["keys", "peer config", "routes", "MTU", "handshake"]),
        "tunnel_budget": ("budget", "Throughput/latency budget",
                          ["peers", "bandwidth", "cipher", "rtt"]),
    },
    "network-privacy": {
        "privacy_net_plan": ("plan", "Privacy-network deployment plan",
                             ["overlay", "naming", "peers", "trust", "operations"]),
        "dns_privacy_check": ("check", "Resolver/privacy-DNS check",
                              ["upstreams", "DNSSEC", "blocklist", "cache", "encryption"]),
        "resolver_budget": ("budget", "Resolver capacity budget",
                            ["qps", "clients", "cache ttl", "upstreams"]),
    },
    "astro-science": {
        "science_pipeline_plan": ("plan", "Scientific pipeline plan",
                                  ["inputs", "solver", "units", "validation", "outputs"]),
        "science_config_check": ("check", "Scientific run config check",
                                 ["parameters", "units", "boundaries", "precision", "seed"]),
        "science_compute_budget": ("budget", "Scientific compute budget",
                                   ["particles", "steps", "resolution", "cores"]),
    },
    "data-viz": {
        "viz_plan": ("plan", "Visualisation plan",
                     ["data model", "encoding", "interaction", "a11y", "publish"]),
        "viz_check": ("check", "Chart spec check",
                      ["dataset", "encoding", "axes", "legends", "accessibility"]),
        "chart_budget": ("budget", "Chart render budget",
                         ["points", "marks", "fps", "payload"]),
    },
    "ui-components": {
        "component_adopt_plan": ("plan", "Component library adoption plan",
                                 ["inventory", "tokens", "theme", "a11y", "rollout"]),
        "component_api_check": ("check", "Component API/a11y check",
                                ["props", "keyboard", "contrast", "focus", "ssr"]),
        "component_bundle_budget": ("budget", "Component bundle budget",
                                    ["components", "gzip", "icons", "css"]),
    },
    "fintech": {
        "ledger_plan": ("plan", "Money-flow integration plan",
                        ["accounts", "ledger", "reconciliation", "reporting", "controls"]),
        "payment_check": ("check", "Payment/ledger check",
                          ["currency", "amounts", "idempotency", "fees", "reconciliation"]),
        "settlement_budget": ("budget", "Settlement/fee budget",
                              ["volume", "fees", "fx", "reserve"]),
    },
    "travel-sports": {
        "trip_plan": ("plan", "Trip/event plan",
                      ["route", "schedule", "budget", "bookings", "contingency"]),
        "dataset_check": ("check", "Open dataset check",
                          ["schema", "coverage", "licence", "freshness", "keys"]),
        "itinerary_budget": ("budget", "Itinerary cost/time budget",
                             ["nights", "distance", "cost per day", "buffer"]),
    },
    "translation-speech": {
        "asr_plan": ("plan", "Speech/translation pipeline plan",
                     ["audio", "model", "language", "post-processing", "delivery"]),
        "model_quality_check": ("check", "Model quality check",
                                ["domain", "languages", "wer/bleu", "latency", "hardware"]),
        "inference_budget": ("budget", "Inference compute budget",
                             ["audio hours", "rtf", "gpu", "concurrency"]),
    },
    "civic-tech": {
        "civic_plan": ("plan", "Civic engagement platform plan",
                       ["identity", "proposals", "moderation", "transparency", "deploy"]),
        "participation_check": ("check", "Participation integrity check",
                                ["vote records", "eligibility", "privacy", "audit trail"]),
        "community_budget": ("budget", "Community capacity budget",
                             ["members", "moderation hours", "storage", "github issues"]),
    },
}

DOMAIN_OPS: Dict[str, List[str]] = {
    domain: list(spec.keys()) for domain, spec in DOMAINS.items()
}

OP_IMPL: Dict[str, str] = {
    op: "empire_impl_lesson_650:" + op
    for spec in DOMAINS.values() for op in spec
}

OP_PARAMS: Dict[str, List[str]] = {
    op: list(ENGINE_PARAMS.get(meta[0], []))
    for spec in DOMAINS.values() for op, meta in spec.items()
}

OP_TITLE: Dict[str, str] = {op: meta[1] for spec in DOMAINS.values() for op, meta in spec.items()}
OP_ENGINE: Dict[str, str] = {op: meta[0] for spec in DOMAINS.values() for op, meta in spec.items()}
OP_DETAIL: Dict[str, List[str]] = {op: list(meta[2]) for spec in DOMAINS.values() for op, meta in spec.items()}


def op_catalog() -> Dict[str, int]:
    """domain -> number of ops (used by the audit + tests)."""
    return {domain: len(ops) for domain, ops in DOMAIN_OPS.items()}


__all__ = ["DOMAINS", "DOMAIN_OPS", "OP_IMPL", "OP_PARAMS", "OP_TITLE",
           "OP_ENGINE", "OP_DETAIL", "ENGINE_PARAMS", "op_catalog"]
