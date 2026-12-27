"""Darts integration for OKtimas — Time series forecasting support.

Provides OKtimas-native access to Darts' time series library.
"""
from __future__ import annotations

import os
import warnings

_DARTS_AVAILABLE = False
try:
    import darts
    _DARTS_AVAILABLE = True
except Exception:
    _DARTS_AVAILABLE = False
    warnings.warn(
        "darts not installed. "
        "Install with: pip install darts"
    )

from brain import memory_layer as ml


def is_darts_available() -> bool:
    """Check if darts is available."""
    return _DARTS_AVAILABLE


def get_darts_status() -> str:
    """Get status of darts integration."""
    if _DARTS_AVAILABLE:
        return "🟡 Darts available"
    return "⚪ Darts not installed"


def darts_memory_add(text: str, namespace: str = "darts") -> str:
    """Add memory using Darts format."""
    full_text = f"[darts] {text}"
    return ml.mem_add(full_text, ns=namespace)


def darts_memory_search(query: str, namespace: str = "darts", k: int = 3) -> list:
    """Search memory using Darts query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def darts_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[darts] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)