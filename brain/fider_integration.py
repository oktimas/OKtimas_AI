"""Fider integration for OKtimas — Feedback Platform.

Provides OKtimas-native access to Fider's feedback platform.
"""
from __future__ import annotations

import os
import warnings

_FIDER_AVAILABLE = False
try:
    import fider
    _FIDER_AVAILABLE = True
except Exception:
    _FIDER_AVAILABLE = False
    warnings.warn(
        "fider not installed. "
        "Install with: pip install fider"
    )

from brain import memory_layer as ml


def is_fider_available() -> bool:
    """Check if fider is available."""
    return _FIDER_AVAILABLE


def get_fider_status() -> str:
    """Get status of fider integration."""
    if _FIDER_AVAILABLE:
        return "🟡 Fider available"
    return "⚪ Fider not installed"


def fider_memory_add(text: str, namespace: str = "fider") -> str:
    """Add memory using Fider format."""
    full_text = f"[fider] {text}"
    return ml.mem_add(full_text, ns=namespace)


def fider_memory_search(query: str, namespace: str = "fider", k: int = 3) -> list:
    """Search memory using Fider query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def fider_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[fider] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
