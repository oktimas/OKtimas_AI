"""Capability gaps tool registration."""
from typing import Any, Dict


def call(op="check", text="", payload="", name=""):
    from brain.capability_gaps import tool_gaps
    return tool_gaps(op=op, text=text, payload=payload, name=name)


TOOLS_GAPS: Dict[str, Dict[str, Any]] = {
    "gaps": {"func": call,
             "desc": "Missing capability fill: proactive triggers (event rules), "
                     "plugin store (local manifests), deploy planner (6-step "
                     "plan + rollback). Dry-run by default. op: check | stats | "
                     "triggers | trigger | plugins | plugin | deploy | audit.",
             "params": ["op", "text", "payload", "name"]}
}


def install(tools: Dict[str, Dict[str, Any]]) -> int:
    added = 0
    for key, spec in TOOLS_GAPS.items():
        if key not in tools:
            tools[key] = spec
            added += 1
    return added
