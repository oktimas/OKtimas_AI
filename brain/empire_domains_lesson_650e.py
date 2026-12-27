"""Domain + op vocabulary for Hassan's tenth list (650 rows, 2026-12-10).

The list is the agent + data + platform stack: agent platforms and browser /
desktop agents, model training and serving, data platforms and BI, web
frameworks in ten languages, databases, search, messaging, Kubernetes and IaC,
identity, security, DFIR, payments, ERP/CRM, email, telephony, notifications,
workflow automation, testing, BaaS, networking, IoT and media servers.

Almost every domain it touches already existed (agent-architecture,
browser-automation, desktop-automation, training-systems, inference-serving,
ml-framework, data-platform, bi-analytics, analytics, workflow-orchestration,
mlops-platform, e-commerce, web-framework*, database, messaging, vector-search,
graph-database, cloud-storage, container-build, kubernetes, security-ops,
observability, iac-terraform, identity-access, dfir-forensics, payments-ledger,
accounting, erp-suite, crm-helpdesk, scheduling, email-marketing, rtc-media,
notification, test-automation, baas-cms, orm-migration, vpn-tunnel, iot-home).
Reusing those means no duplicated code: `brain/empire_repos.py` merges this
module with ``setdefault``.

Only the one domain that genuinely had no vocabulary is declared here:

    search-engine

Design rules (same contract as the 948 / 920 / 650c / 650d batches):

* one auditable registry: ``DOMAINS`` -> ops with (engine, title, detail)
* ``DOMAIN_OPS`` / ``OP_IMPL`` / ``OP_PARAMS`` are derived, so an op cannot
  exist without an implementation pointer or declared parameters
* op names are prefixed (``se_``) because plain names such as ``index_plan``
  already belong to other batches — a silent collision would run their impl
* no upstream source is copied; ops run the shared native engines in
  ``brain/empire_impl_lesson_650e.py``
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
    "search-engine": {
        "se_index_plan": ("plan", "Index build plan",
                          ["analyser", "mapping", "shards/replicas", "bulk size",
                           "reindex window"]),
        "se_index_check": ("check", "Index / query check",
                           ["schema drift", "stop words", "synonyms", "typo tolerance",
                            "result ordering"]),
        "se_index_budget": ("budget", "Index size / latency budget",
                            ["docs", "index size", "p95 latency", "memory", "disk"]),
        "se_query_matrix": ("matrix", "Query × language matrix",
                            ["queries", "languages", "filters", "facets", "ranking"]),
    },
}

DOMAIN_OPS: Dict[str, List[str]] = {
    domain: list(spec.keys()) for domain, spec in DOMAINS.items()
}

OP_IMPL: Dict[str, str] = {
    op: "empire_impl_lesson_650e:" + op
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
