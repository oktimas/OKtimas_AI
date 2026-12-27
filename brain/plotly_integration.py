"""Plotly integration for OKtimas — Plotting.

Provides OKtimas-native access to Plotly's plotting.
"""
from __future__ import annotations

import os
import warnings

_PLOTLY_AVAILABLE = False
try:
    import plotly
    _PLOTLY_AVAILABLE = True
except Exception:  # optional dep: ImportError + runtime loader errors:
    _PLOTLY_AVAILABLE = False
    warnings.warn(
        "plotly not installed. Install with: pip install plotly"
    )

from brain import memory_layer as ml

def is_plotly_available() -> bool:
    """Check if plotly is available."""
    return _PLOTLY_AVAILABLE

def get_plotly_status() -> str:
    """Get status of plotly integration."""
    if _PLOTLY_AVAILABLE:
        return "🟡 Plotly available"
    return "⚪ Plotly not installed"

def plotly_memory_add(text: str, namespace: str = "plotly") -> str:
    """Add memory using Plotly format."""
    full_text = f"[plotly] {text}"
    return ml.mem_add(full_text, ns=namespace)

def plotly_memory_search(query: str, namespace: str = "plotly", k: int = 3) -> list:
    """Search memory using Plotly query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows

def plotly_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[plotly] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
