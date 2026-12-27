"""LightRAG integration for OKtimas — Lightweight RAG.

Provides OKtimas-native access to LightRAG's lightweight retrieval-augmented generation.
"""
from __future__ import annotations

import os
import warnings

_LIGHTRAG_AVAILABLE = False
try:
    import lightrag
    _LIGHTRAG_AVAILABLE = True
except Exception:
    _LIGHTRAG_AVAILABLE = False
    warnings.warn(
        "lightrag not installed. "
        "Install with: pip install lightrag"
    )

from brain import memory_layer as ml


def is_lightrag_available() -> bool:
    """Check if lightrag is available."""
    return _LIGHTRAG_AVAILABLE


def get_lightrag_status() -> str:
    """Get status of lightrag integration."""
    if _LIGHTRAG_AVAILABLE:
        return "🟡 LightRAG available"
    return "⚪ LightRAG not installed"


def lightrag_memory_add(text: str, namespace: str = "lightrag") -> str:
    """Add memory using LightRAG format."""
    full_text = f"[lightrag] {text}"
    return ml.mem_add(full_text, ns=namespace)


def lightrag_memory_search(query: str, namespace: str = "lightrag", k: int = 3) -> list:
    """Search memory using LightRAG query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def lightrag_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[lightrag] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)