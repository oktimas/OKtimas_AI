"""AI Hedge Fund integration for OKtimas — AI-powered hedge fund support.

Provides OKtimas-native access to AI Hedge Fund's AI-driven investment strategies.
"""
from __future__ import annotations

import os
import warnings

_AI_HEDGE_FUND_AVAILABLE = False
try:
    import ai_hedge_fund
    _AI_HEDGE_FUND_AVAILABLE = True
except Exception:
    _AI_HEDGE_FUND_AVAILABLE = False
    warnings.warn(
        "ai-hedge-fund not installed. "
        "Install with: pip install ai-hedge-fund"
    )

from brain import memory_layer as ml


def is_ai_hedge_fund_available() -> bool:
    """Check if ai-hedge-fund is available."""
    return _AI_HEDGE_FUND_AVAILABLE


def get_ai_hedge_fund_status() -> str:
    """Get status of ai-hedge-fund integration."""
    if _AI_HEDGE_FUND_AVAILABLE:
        return "🟡 AI Hedge Fund available"
    return "⚪ AI Hedge Fund not installed"


def ai_hedge_fund_memory_add(text: str, namespace: str = "ai_hedge_fund") -> str:
    """Add memory using AI Hedge Fund format."""
    full_text = f"[ai_hedge_fund] {text}"
    return ml.mem_add(full_text, ns=namespace)


def ai_hedge_fund_memory_search(query: str, namespace: str = "ai_hedge_fund", k: int = 3) -> list:
    """Search memory using AI Hedge Fund query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def ai_hedge_fund_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[ai_hedge_fund] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)