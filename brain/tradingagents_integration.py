"""TradingAgents integration for OKtimas — Trading agents support.

Provides OKtimas-native access to TradingAgents' trading agent framework.
"""
from __future__ import annotations

import os
import warnings

_TRADINGAGENTS_AVAILABLE = False
try:
    import tradingagents
    _TRADINGAGENTS_AVAILABLE = True
except Exception:
    _TRADINGAGENTS_AVAILABLE = False
    warnings.warn(
        "tradingagents not installed. "
        "Install with: pip install tradingagents"
    )

from brain import memory_layer as ml


def is_tradingagents_available() -> bool:
    """Check if tradingagents is available."""
    return _TRADINGAGENTS_AVAILABLE


def get_tradingagents_status() -> str:
    """Get status of tradingagents integration."""
    if _TRADINGAGENTS_AVAILABLE:
        return "🟡 TradingAgents available"
    return "⚪ TradingAgents not installed"


def tradingagents_memory_add(text: str, namespace: str = "tradingagents") -> str:
    """Add memory using TradingAgents format."""
    full_text = f"[tradingagents] {text}"
    return ml.mem_add(full_text, ns=namespace)


def tradingagents_memory_search(query: str, namespace: str = "tradingagents", k: int = 3) -> list:
    """Search memory using TradingAgents query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def tradingagents_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[tradingagents] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)