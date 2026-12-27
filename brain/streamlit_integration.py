"""Streamlit integration for OKtimas — Web App Framework.

Provides OKtimas-native access to Streamlit's web framework.
"""
from __future__ import annotations

import os
import warnings

_STREAMLIT_AVAILABLE = False
try:
    import streamlit
    _STREAMLIT_AVAILABLE = True
except Exception:
    _STREAMLIT_AVAILABLE = False
    warnings.warn(
        "streamlit not installed. "
        "Install with: pip install streamlit"
    )

from brain import memory_layer as ml


def is_streamlit_available() -> bool:
    """Check if streamlit is available."""
    return _STREAMLIT_AVAILABLE


def get_streamlit_status() -> str:
    """Get status of streamlit integration."""
    if _STREAMLIT_AVAILABLE:
        return "🟡 Streamlit available"
    return "⚪ Streamlit not installed"


def streamlit_memory_add(text: str, namespace: str = "streamlit") -> str:
    """Add memory using Streamlit format."""
    full_text = f"[streamlit] {text}"
    return ml.mem_add(full_text, ns=namespace)


def streamlit_memory_search(query: str, namespace: str = "streamlit", k: int = 3) -> list:
    """Search memory using Streamlit query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def streamlit_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[streamlit] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
