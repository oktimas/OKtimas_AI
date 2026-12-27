"""Live adapters tool registration — hard-gated, secret-safe."""
from typing import Any, Dict


def call(op="check", text="", payload="", confirm=""):
    from brain.live_adapters import tool_live
    return tool_live(op=op, text=text, payload=payload, confirm=confirm)


TOOLS_LIVE: Dict[str, Dict[str, Any]] = {
    "live": {"func": call,
             "desc": "Live HTTP adapters (github/anthropic/stripe/alpaca/telegram/"
                     "slack). DRY-RUN by default; real network call needs "
                     "confirm=yes AND OKTIMAS_LIVE_ACTION=1. Keys from env or "
                     "~/.oktimas/vault.json, masked in all logs. op: check | "
                     "stats | services | key | probe | github_issue | "
                     "github_probe | anthropic_chat | stripe_payment | "
                     "alpaca_order | telegram_send | slack_post | audit.",
             "params": ["op", "text", "payload", "confirm"]}
}


def install(tools: Dict[str, Dict[str, Any]]) -> int:
    added = 0
    for key, spec in TOOLS_LIVE.items():
        if key not in tools:
            tools[key] = spec
            added += 1
    return added
