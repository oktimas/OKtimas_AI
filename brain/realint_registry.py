"""Real Integrations tool registration (approval-gated, secret-safe)."""
from typing import Any, Dict


def call(op="check", text="", payload="", name=""):
    from brain.real_integrations import tool_realint
    return tool_realint(op=op, text=text, payload=payload, name=name)


TOOLS_REALINT: Dict[str, Dict[str, Any]] = {
    "realint": {"func": call,
                "desc": "Approval-gated real integrations + success tracker: "
                        "credential audit (masked, no values), OAuth/broker/"
                        "payment action PREPARATION only (no network), arm "
                        "requires OKTIMAS_LIVE_ACTION=1 + confirm=yes, task "
                        "success-rate tracking with trend/alerts. op: check | "
                        "stats | creds | status | dry | arm | outcomes | alerts.",
                "params": ["op", "text", "payload", "name"]}
}


def install(tools: Dict[str, Dict[str, Any]]) -> int:
    added = 0
    for key, spec in TOOLS_REALINT.items():
        if key not in tools:
            tools[key] = spec
            added += 1
    return added
