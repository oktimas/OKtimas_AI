"""Domain + op vocabulary for Hassan's thirteenth list (650 rows, 2026-12-16).

The list is the working developer stack plus the curated-index block:

    python packaging, linters/type checkers, profilers, office/PDF/spreadsheet,
    statistics, anomaly detection, recommender systems, JS/TS frontend, Node
    backends, rich-text editors, calendars, Go, Rust, JVM, Ruby/PHP, terminals,
    CLI tooling, analytics, Postgres/Redis/Kafka/Kubernetes, networking and
    security scanners, payments, ERP/CRM/helpdesk, BaaS, IoT, media servers,
    gaming and `awesome-*` knowledge indexes.

Almost every domain already existed (see `brain.empire_repos.DOMAIN_OPS`), and
this module only declares the four genuine gaps:

    office-docs        document production (docx/xlsx/odf/pdf) has no vocabulary
    recommender-systems  ranking/recommendation has no vocabulary
    rich-text-editor   block/inline document editing has no vocabulary
    jvm-ecosystem      the JVM library stack has no vocabulary

Design rules (same contract as the 650c / 650d / 650gk batches):

* one auditable registry: ``DOMAINS`` -> ops with (engine, title, detail)
* ``DOMAIN_OPS`` / ``OP_IMPL`` / ``OP_PARAMS`` are derived, so an op cannot
  exist without an implementation pointer or declared parameters
* no upstream source is copied; ops run the shared native engines in
  ``brain/empire_impl_lesson_650m.py`` via ``brain.empire_engines.build_ops``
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
    "office-docs": {
        "doc_plan": ("plan", "Document production plan",
                     ["deliverable", "template", "styles", "page setup", "sections"]),
        "doc_structure_check": ("check", "Structure / reference integrity check",
                                ["headings", "TOC", "tables", "captions", "cross-refs"]),
        "doc_export_budget": ("budget", "Export size / time budget",
                              ["pages", "images", "tables", "fonts", "export target"]),
        "doc_field_matrix": ("matrix", "Document × metadata field matrix",
                             ["documents", "fields", "placeholders", "sources", "required"]),
    },
    "recommender-systems": {
        "rec_plan": ("plan", "Recommender experiment plan",
                     ["data source", "features", "model family", "objective", "metrics"]),
        "rec_quality_check": ("check", "Offline evaluation sanity check",
                              ["split", "leakage", "cold start", "coverage", "baseline"]),
        "rec_serving_budget": ("budget", "Candidate / serving budget",
                               ["candidates", "latency", "QPS", "memory", "index size"]),
        "rec_feature_matrix": ("matrix", "User × item feature matrix",
                               ["users", "items", "signals", "sparsity", "negative sampling"]),
    },
    "rich-text-editor": {
        "rte_plan": ("plan", "Editor document-model plan",
                     ["nodes", "marks", "schema", "serialisation", "collab model"]),
        "rte_schema_check": ("check", "Schema / command compatibility check",
                             ["nodes", "marks", "commands", "paste rules", "extensions"]),
        "rte_payload_budget": ("budget", "Document size / parse budget",
                               ["blocks", "inline nodes", "attachments", "parse time", "memory"]),
        "rte_command_matrix": ("matrix", "Command × node support matrix",
                               ["commands", "node types", "marks", "keyboard", "fallbacks"]),
    },
    "jvm-ecosystem": {
        "jvm_plan": ("plan", "JVM service / library plan",
                     ["build tool", "modules", "runtime", "dependencies", "packaging"]),
        "jvm_config_check": ("check", "Dependency / BOM consistency check",
                             ["versions", "BOM", "transitives", "Java target", "conflicts"]),
        "jvm_heap_budget": ("budget", "Heap / GC / thread budget",
                            ["heap", "GC", "threads", "allocation rate", "pause target"]),
        "jvm_feature_matrix": ("matrix", "Feature × module matrix",
                               ["features", "modules", "profiles", "runtime", "optional"]),
    },
}

DOMAIN_OPS: Dict[str, List[str]] = {
    domain: list(spec.keys()) for domain, spec in DOMAINS.items()
}

OP_IMPL: Dict[str, str] = {
    op: "empire_impl_lesson_650m:" + op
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
