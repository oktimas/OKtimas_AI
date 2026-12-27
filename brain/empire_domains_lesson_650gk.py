"""Domain + op vocabulary for Hassan's ninth list (650 rows, 2026-12-15).

The list is a learning / cloud / stack corpus: CS curricula and interview books,
AWS/Azure/GCP SDK + sample repos, web/Next/Supabase/Firebase stacks, AI cookbooks,
ML toolkits, databases and queues, containers/Kubernetes/IaC, security tooling,
payments/ERP/commerce, voice + messaging, mobile, embedded/robotics, self-hosting
and observability.

Almost every domain it touches already exists in `brain.empire_repos.DOMAIN_OPS`
(web-framework, baas-cms, ui-components, prompt-optimization, mlops-platform,
agent-sdk, ml-framework, time-series, statistics, datasets, database, task-queue,
search-engine, graph-database, data-platform, container-build, kubernetes,
iac-terraform, security-ops, observability, scaffolding, dfir-forensics,
secrets-crypto, secrets-scan, fintech, erp-suite, crm-helpdesk, messaging,
rtc-media, voice-stack, workflow-orchestration, test-automation, mobile-framework,
embedded-firmware, robotics-middleware, self-hosting, monitoring, desktop-app,
e-commerce, home-automation, game-engine, web-3d, terminal-shell, vcs-release,
security-wordlists, serverless, web-animation, database).

Only the TWO domains that genuinely had no vocabulary are declared here:

    learning-corpus      cloud-sdk

Design rules (same contract as the 948 / 920 / 650c batches):

* one auditable registry: ``DOMAINS`` -> ops with (engine, title, detail)
* ``DOMAIN_OPS`` / ``OP_IMPL`` / ``OP_PARAMS`` are derived, so an op cannot
  exist without an implementation pointer or declared parameters
* no upstream source is copied; ops run the shared native engines in
  ``brain/empire_impl_lesson_650gk.py`` (which binds `brain.empire_engines`)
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
    "learning-corpus": {
        "curriculum_map": ("matrix", "Curriculum map",
                           ["tracks", "prerequisites", "modules", "checkpoints",
                            "time per module"]),
        "study_plan": ("plan", "Study plan",
                       ["goal", "hours/week", "start level", "practice loop",
                        "review cadence"]),
        "corpus_audit": ("check", "Corpus / repo audit",
                         ["license", "language", "size", "duplicate content",
                          "dead links", "maintenance signal"]),
        "exercise_plan": ("plan", "Exercise plan",
                          ["problem set", "difficulty ladder", "test harness",
                           "solution path"]),
    },
    "cloud-sdk": {
        "sdk_plan": ("plan", "SDK integration plan",
                     ["services", "language", "auth mode", "region", "packaging"]),
        "auth_check": ("check", "Credential / auth check",
                       ["credential source", "scope", "rotation", "least privilege",
                        "secret storage"]),
        "quota_budget": ("budget", "Quota / cost budget",
                         ["calls/day", "rate", "payload size", "retries", "unit price"]),
        "sample_matrix": ("matrix", "Sample coverage matrix",
                          ["service", "language", "sample type", "runnable", "tested"]),
    },
}

DOMAIN_OPS: Dict[str, List[str]] = {
    domain: list(spec.keys()) for domain, spec in DOMAINS.items()
}

OP_IMPL: Dict[str, str] = {
    op: "empire_impl_lesson_650gk:" + op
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
