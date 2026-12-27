"""Domain + op extensions for Hassan's sixth list (650 docs/SDK rows).

This batch is mostly SDK/UI/RAG/MCP/evals documentation.  Thirty of its sections
map onto domains the programme already owns (`agent-sdk`, `mcp-server`,
`rag-graph`, `voice-stack`, `autonomy-stack`, `observability`, `lms-platform`…),
so only four genuinely new domains are registered here — that is how duplicate
work is avoided instead of duplicated.

Contract is identical to `empire_domains_lesson_948.py`:

    DOMAIN_OPS  domain -> ordered ops
    OP_IMPL     op -> "impl_module:function" (lazy, resolved by empire_repos)
    OP_PARAMS   op -> accepted kwargs
    OP_TITLE / OP_ENGINE / OP_DETAIL  metadata for the shared engines

`brain/empire_repos.py` merges these with ``setdefault``; an op name that already
exists anywhere in the programme is never redefined.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

ENGINE_PARAMS: Dict[str, List[str]] = {
    "plan": ["goal", "target", "platform", "notes", "data"],
    "budget": ["count", "size", "budget", "target", "fps", "resolution"],
    "check": ["path", "data", "format", "notes", "text", "fields"],
    "matrix": ["query", "platform", "format", "language"],
    "schema": ["entity", "fields", "target"],
}

DOMAINS: Dict[str, Dict[str, Tuple[str, str, List[str]]]] = {
    "iot-home": {
        "home_plan": ("plan", "Smart-home deployment plan",
                      ["controller", "devices", "automations", "dashboards", "backup"]),
        "device_check": ("check", "Device/automation check",
                         ["entity id", "availability", "triggers", "conditions", "actions"]),
        "iot_budget": ("budget", "IoT message budget",
                       ["devices", "updates/min", "payload", "broker"]),
    },
    "web-3d": {
        "scene_graph_plan": ("plan", "3D scene-graph plan",
                             ["assets", "materials", "lights", "camera", "performance"]),
        "asset_check_3d": ("check", "3D asset check",
                           ["glTF validity", "textures", "draw calls", "bounds"]),
        "render_budget_3d": ("budget", "3D render budget",
                             ["triangles", "draw calls", "target fps", "resolution"]),
    },
    "e-commerce": {
        "store_plan": ("plan", "Storefront deployment plan",
                       ["catalog", "checkout", "payments", "shipping", "analytics"]),
        "store_catalog_check": ("check", "Catalog/checkout check",
                                ["SKU", "price", "stock", "tax", "currency"]),
        "store_budget": ("budget", "Store capacity budget",
                         ["SKUs", "orders/day", "page weight", "workers"]),
    },
    "crm-helpdesk": {
        "crm_plan": ("plan", "CRM/helpdesk integration plan",
                     ["contacts", "pipeline", "tickets", "SLA", "reporting"]),
        "pipeline_check": ("check", "Pipeline/SLA check",
                           ["stages", "owners", "SLA clock", "escalation"]),
        "ticket_budget": ("budget", "Helpdesk workload budget",
                          ["tickets/day", "agents", "handle time", "SLA"]),
    },
}

DOMAIN_OPS: Dict[str, List[str]] = {d: list(spec) for d, spec in DOMAINS.items()}
OP_IMPL: Dict[str, str] = {
    op: "empire_impl_lesson_650b:" + op for spec in DOMAINS.values() for op in spec
}
OP_PARAMS: Dict[str, List[str]] = {
    op: list(ENGINE_PARAMS.get(meta[0], []))
    for spec in DOMAINS.values() for op, meta in spec.items()
}
OP_TITLE: Dict[str, str] = {op: meta[1] for spec in DOMAINS.values() for op, meta in spec.items()}
OP_ENGINE: Dict[str, str] = {op: meta[0] for spec in DOMAINS.values() for op, meta in spec.items()}
OP_DETAIL: Dict[str, List[str]] = {op: list(meta[2]) for spec in DOMAINS.values() for op, meta in spec.items()}


def op_catalog() -> Dict[str, int]:
    return {d: len(ops) for d, ops in DOMAIN_OPS.items()}


__all__ = ["DOMAINS", "DOMAIN_OPS", "OP_IMPL", "OP_PARAMS", "OP_TITLE",
           "OP_ENGINE", "OP_DETAIL", "ENGINE_PARAMS", "op_catalog"]
