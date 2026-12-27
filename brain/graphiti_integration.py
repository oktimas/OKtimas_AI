"""Graphiti integration for OKtimas — Knowledge Graph.

Provides OKtimas-native access to Graphiti's knowledge graph tool.
"""
from __future__ import annotations

import os
import warnings

_GRAPHITI_AVAILABLE = False
try:
    import graphiti
    _GRAPHITI_AVAILABLE = True
except Exception:
    _GRAPHITI_AVAILABLE = False
    warnings.warn(
        "graphiti not installed. "
        "Install with: pip install graphiti"
    )

from brain import memory_layer as ml


def is_graphiti_available() -> bool:
    """Check if graphiti is available."""
    return _GRAPHITI_AVAILABLE


def get_graphiti_status() -> str:
    """Get status of graphiti integration."""
    if _GRAPHITI_AVAILABLE:
        return "🟡 Graphiti available"
    return "⚪ Graphiti not installed"


def graphiti_memory_add(text: str, namespace: str = "graphiti") -> str:
    """Add memory using Graphiti format."""
    full_text = f"[graphiti] {text}"
    return ml.mem_add(full_text, ns=namespace)


def graphiti_memory_search(query: str, namespace: str = "graphiti", k: int = 3) -> list:
    """Search memory using Graphiti query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def graphiti_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[graphiti] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)