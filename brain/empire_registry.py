"""Empire Ops tool registration (Phase 6/7, paper-mode only)."""
from typing import Any, Dict


def call(op="check", text="", payload="", name=""):
    from brain.empire_ops import tool_empire
    return tool_empire(op=op, text=text, payload=payload, name=name)


TOOLS_EMPIRE: Dict[str, Dict[str, Any]] = {
    "empire": {"func": call,
               "desc": "Empire Ops Phase 6/7 (paper/offline only): 8 capability "
                       "pillars, paper trading backtests with risk gates, "
                       "finance ledger (cost/revenue/ROI), scale playbooks. "
                       "NO live broker, NO payments, NO messages sent. "
                       "op: check | stats | pillars | run | price | backtest | "
                       "portfolio | reset_portfolio | ledger | plan | playbooks.",
               "params": ["op", "text", "payload", "name"]}
}


def install(tools: Dict[str, Dict[str, Any]]) -> int:
    added = 0
    for key, spec in TOOLS_EMPIRE.items():
        if key not in tools:
            tools[key] = spec
            added += 1
    return added
