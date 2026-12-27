"""Domain + op vocabulary for Hassan's eighth list (650 rows, 2026-12-10).

The list is the AI serving / RAG / MCP / automation stack.  Almost every domain
it touches already existed (inference-serving, rag-graph, vector-search, memory,
mcp-server, workflow-orchestration, data-platform, bi-analytics, baas-cms,
docs-tooling, erp→accounting, e-commerce, crm-helpdesk, scheduling, email-server,
analytics, observability, clinical-informatics, learning-science, civic-tech,
image, video, voice-stack, asr-speech, browser-automation, test-automation,
game-engine, robotics-middleware, iot-home, rtc-media, video-editing,
photo-management, mobile-framework, network-privacy, vpn-tunnel, dns-proxy,
task-queue, ui-framework, accounting).  Reusing those means no duplicated code:
`brain/empire_repos.py` merges this module with ``setdefault``.

Only the eight domains that genuinely had no vocabulary are declared here:

    ai-gateway  spreadsheet  erp-suite  email-marketing
    feature-flags  desktop-automation  notification  game-library

Design rules (same contract as the 948 / 920 batches):

* one auditable registry: ``DOMAINS`` -> ops with (engine, title, detail)
* ``DOMAIN_OPS`` / ``OP_IMPL`` / ``OP_PARAMS`` are derived, so an op cannot
  exist without an implementation pointer or declared parameters
* no upstream source is copied; ops run the shared native engines in
  ``brain/empire_impl_lesson_650c.py``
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
    "ai-gateway": {
        "route_model": ("plan", "Model routing plan",
                        ["intent/task class", "candidate models", "cost vs latency weights",
                         "context limit", "fallback chain"]),
        "fallback_plan": ("plan", "Fallback + retry ladder",
                          ["primary provider", "retryable errors", "budget guard",
                           "degrade path", "alert hook"]),
        "cost_estimate": ("budget", "Per-call cost estimate",
                          ["prompt tokens", "completion tokens", "price per 1M",
                           "calls/day", "cache hit rate"]),
        "gateway_rate_plan": ("plan", "Rate-limit / quota policy",
                            ["per-key rpm", "burst allowance", "backoff", "429 handling",
                             "quota reset window"]),
    },
    "spreadsheet": {
        "sheet_plan": ("plan", "Workbook layout plan",
                       ["sheet list", "header row", "column types", "freeze panes",
                        "print area"]),
        "formula_check": ("check", "Formula dependency check",
                          ["refs", "cycles", "ranges", "volatile functions", "errors"]),
        "range_plan": ("matrix", "Range / named-range map",
                       ["input cells", "calc block", "output block", "named ranges"]),
        "pivot_plan": ("plan", "Pivot / summary plan",
                       ["source range", "row fields", "column fields", "measures",
                        "filters"]),
    },
    "erp-suite": {
        "module_map": ("matrix", "ERP module map",
                       ["accounting", "inventory", "sales", "purchase", "hr", "manufacturing"]),
        "erp_ledger_plan": ("plan", "Ledger / chart-of-accounts plan",
                        ["chart of accounts", "journals", "tax codes", "period close",
                         "reconciliation"]),
        "stock_plan": ("budget", "Inventory / stock budget",
                       ["sku count", "locations", "movements/day", "safety stock"]),
        "payroll_plan": ("plan", "Payroll / HR run plan",
                         ["employees", "pay components", "statutory rules", "payslip",
                          "bank file"]),
    },
    "email-marketing": {
        "campaign_plan": ("plan", "Campaign plan",
                          ["audience segment", "template", "send schedule", "tracking",
                           "unsubscribe path"]),
        "list_hygiene": ("check", "List hygiene check",
                         ["duplicates", "invalid syntax", "role accounts", "hard bounces",
                          "consent source"]),
        "send_budget": ("budget", "Send volume / throughput budget",
                        ["list size", "batch size", "per-hour cap", "warm-up ramp"]),
        "deliverability_check": ("check", "Deliverability check",
                                 ["SPF", "DKIM", "DMARC", "rDNS", "blocklist", "complaint rate"]),
    },
    "feature-flags": {
        "flag_plan": ("plan", "Flag design plan",
                      ["key", "type", "default", "owners", "cleanup date"]),
        "rollout_pct": ("budget", "Rollout percentage plan",
                        ["stages", "percentage", "guardrail metric", "rollback trigger"]),
        "variant_assign": ("check", "Variant assignment check",
                           ["buckets", "weights", "stickiness key", "exposure event"]),
        "exposure_audit": ("check", "Exposure audit",
                           ["events", "logging", "dedupe", "sample rate", "bias check"]),
    },
    "desktop-automation": {
        "action_plan": ("plan", "Desktop action plan",
                        ["target app", "window", "input steps", "wait/verify", "cleanup"]),
        "window_map": ("matrix", "Window / control map",
                       ["title", "class", "role", "automation id", "index"]),
        "selector_strategy": ("plan", "Selector strategy",
                              ["accessibility id", "image match", "coordinates", "fallback"]),
        "risk_check": ("check", "Input risk check",
                       ["irreversible", "admin rights", "money movement", "external send",
                        "confirmation shown"]),
    },
    "notification": {
        "channel_plan": ("matrix", "Notification channel matrix",
                         ["email", "sms", "push", "webhook", "in-app"]),
        "notify_dedup_plan": ("plan", "Dedup / aggregation plan",
                       ["dedupe key", "window", "digest", "suppression rules"]),
        "escalation_plan": ("plan", "Escalation ladder",
                            ["severity", "ack timeout", "next tier", "stop condition"]),
        "quiet_hours": ("check", "Quiet-hours policy check",
                        ["timezone", "window", "override list", "critical bypass"]),
    },
    "game-library": {
        "game_scan": ("plan", "Game library scan plan",
                         ["roots", "launchers", "manifests", "dedupe", "resume"]),
        "metadata_match": ("check", "Metadata match check",
                           ["title", "platform", "store id", "artwork", "mismatch report"]),
        "playtime_stats": ("budget", "Playtime / storage stats",
                           ["sessions", "hours", "disk use", "save size"]),
        "save_backup_plan": ("plan", "Save / backup plan",
                        ["save paths", "cloud target", "versioning", "restore test"]),
    },
}

DOMAIN_OPS: Dict[str, List[str]] = {
    domain: list(spec.keys()) for domain, spec in DOMAINS.items()
}

OP_IMPL: Dict[str, str] = {
    op: "empire_impl_lesson_650c:" + op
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
