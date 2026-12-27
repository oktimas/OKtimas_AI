"""Metabase integration for OKtimas — Business Intelligence.

Provides OKtimas-native access to Metabase's business intelligence.
"""
from __future__ import annotations

import os
import warnings

_METABASE_AVAILABLE = False
try:
    import metabase
    _METABASE_AVAILABLE = True
except Exception:
    _METABASE_AVAILABLE = False
    warnings.warn(
        "metabase not installed. "
        "Install with: pip install metabase"
    )

from brain import memory_layer as ml


def is_metabase_available() -> bool:
    """Check if metabase is available."""
    return _METABASE_AVAILABLE


def get_metabase_status() -> str:
    """Get status of metabase integration."""
    if _METABASE_AVAILABLE:
        return "🟡 Metabase available"
    return "⚪ Metabase not installed"


def metabase_memory_add(text: str, namespace: str = "metabase") -> str:
    """Add memory using Metabase format."""
    full_text = f"[metabase] {text}"
    return ml.mem_add(full_text, ns=namespace)


def metabase_memory_search(query: str, namespace: str = "metabase", k: int = 3) -> list:
    """Search memory using Metabase query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def metabase_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[metabase] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
