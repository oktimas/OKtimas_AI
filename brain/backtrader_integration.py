"""Backtrader integration for OKtimas — Backtesting support.

Provides OKtimas-native access to Backtrader's backtesting engine.
"""
from __future__ import annotations

import os
import warnings

_BACKTRADER_AVAILABLE = False
try:
    import backtrader
    _BACKTRADER_AVAILABLE = True
except Exception:
    _BACKTRADER_AVAILABLE = False
    warnings.warn(
        "backtrader not installed. "
        "Install with: pip install backtrader"
    )

from brain import memory_layer as ml


def is_backtrader_available() -> bool:
    """Check if backtrader is available."""
    return _BACKTRADER_AVAILABLE


def get_backtrader_status() -> str:
    """Get status of backtrader integration."""
    if _BACKTRADER_AVAILABLE:
        return "🟡 Backtrader available"
    return "⚪ Backtrader not installed"


def backtrader_memory_add(text: str, namespace: str = "backtrader") -> str:
    """Add memory using Backtrader format."""
    full_text = f"[backtrader] {text}"
    return ml.mem_add(full_text, ns=namespace)


def backtrader_memory_search(query: str, namespace: str = "backtrader", k: int = 3) -> list:
    """Search memory using Backtrader query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def backtrader_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[backtrader] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)