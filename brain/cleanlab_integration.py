"""Cleanlab integration for OKtimas — Data Quality.

Provides OKtimas-native access to Cleanlab's data quality tools.
"""
from __future__ import annotations

import os
import warnings

_CLEANLAB_AVAILABLE = False
try:
    import cleanlab
    _CLEANLAB_AVAILABLE = True
except Exception:  # optional dep: ImportError + runtime loader errors:
    _CLEANLAB_AVAILABLE = False
    warnings.warn(
        "cleanlab not installed." " Install with: pip install cleanlab"
    )

from brain import memory_layer as ml


def is_cleanlab_available() -> bool:
    """Check if cleanlab is available."""
    return _CLEANLAB_AVAILABLE


def get_cleanlab_status() -> str:
    """Get status of cleanlab integration."""
    if _CLEANLAB_AVAILABLE:
        return "🟡 Cleanlab available"
    return "⚪ Cleanlab not installed"


def cleanlab_memory_add(text: str, namespace: str = "cleanlab") -> str:
    """Add memory using Cleanlab format."""
    full_text = f"[cleanlab] {text}"
    return ml.mem_add(full_text, ns=namespace)


def cleanlab_memory_search(query: str, namespace: str = "cleanlab", k: int = 3) -> list:
    """Search memory using Cleanlab query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def cleanlab_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[cleanlab] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
