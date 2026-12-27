"""Domain + op extensions for Hassan's seventh list (168 agent/SDK rows).

This batch mostly reuses domains the programme already owns (`agent-sdk`,
`agent-harness`, `rag-graph`, `mcp-server`, `voice-stack`, `vector-search`,
`security-ops`, `benchmark`, `inference-serving`…).  Only two genuinely new
domains are registered — browser automation and computer-use agents — and both
dispatch to the shared engines, so the batch adds no engine code.

`brain/empire_repos.py` merges these with ``setdefault``; existing op names are
never redefined.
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
    "browser-automation": {
        "browser_plan": ("plan", "Browser automation plan",
                         ["target site", "selectors", "actions", "waits", "evidence"]),
        "selector_check": ("check", "Selector/step check",
                           ["selector syntax", "uniqueness", "visibility", "stability"]),
        "browser_budget": ("budget", "Browser run budget",
                           ["pages", "steps/page", "timeout", "parallel"]),
    },
    "computer-use": {
        "computer_plan": ("plan", "Computer-use task plan",
                          ["screen", "perception", "action", "verification", "recovery"]),
        "action_check": ("check", "GUI action check",
                         ["target element", "coordinates", "confirmation", "reversibility"]),
        "vision_budget": ("budget", "Screen-vision budget",
                          ["screenshots/min", "resolution", "model", "tokens"]),
    },
}

DOMAIN_OPS: Dict[str, List[str]] = {d: list(spec) for d, spec in DOMAINS.items()}
OP_IMPL: Dict[str, str] = {
    op: "empire_impl_lesson_168:" + op for spec in DOMAINS.values() for op in spec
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
