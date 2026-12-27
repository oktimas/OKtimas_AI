"""CCXT integration for OKtimas — Cryptocurrency trading support.

Provides OKtimas-native access to CCXT's cryptocurrency trading library.
"""
from __future__ import annotations

import os
import warnings

_CCXT_AVAILABLE = False
try:
    import ccxt
    _CCXT_AVAILABLE = True
except Exception:
    _CCXT_AVAILABLE = False
    warnings.warn(
        "ccxt not installed. "
        "Install with: pip install ccxt"
    )

from brain import memory_layer as ml


def is_ccxt_available() -> bool:
    """Check if ccxt is available."""
    return _CCXT_AVAILABLE


def get_ccxt_status() -> str:
    """Get status of ccxt integration."""
    if _CCXT_AVAILABLE:
        return "🟡 CCXT available"
    return "⚪ CCXT not installed"


def ccxt_memory_add(text: str, namespace: str = "ccxt") -> str:
    """Add memory using CCXT format."""
    full_text = f"[ccxt] {text}"
    return ml.mem_add(full_text, ns=namespace)


def ccxt_memory_search(query: str, namespace: str = "ccxt", k: int = 3) -> list:
    """Search memory using CCXT query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def ccxt_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[ccxt] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)