"""FlagEmbedding integration for OKtimas — Embedding Models.

Provides OKtimas-native access to FlagEmbedding's models.
"""
from __future__ import annotations

import os
import warnings

_FLAGEMBEDDING_AVAILABLE = False
try:
    import FlagEmbedding
    _FLAGEMBEDDING_AVAILABLE = True
except Exception:  # optional dep: ImportError + runtime loader errors:
    _FLAGEMBEDDING_AVAILABLE = False
    warnings.warn(
        "FlagEmbedding not installed. "
        "Install with: pip install FlagEmbedding"
    )

from brain import memory_layer as ml


def is_flagembedding_available() -> bool:
    """Check if FlagEmbedding is available."""
    return _FLAGEMBEDDING_AVAILABLE


def get_flagembedding_status() -> str:
    """Get status of FlagEmbedding integration."""
    if _FLAGEMBEDDING_AVAILABLE:
        return "🟡 FlagEmbedding available"
    return "⚪ FlagEmbedding not installed"


def flagembedding_memory_add(text: str, namespace: str = "flagembedding") -> str:
    """Add memory using FlagEmbedding format."""
    full_text = f"[flagembedding] {text}"
    return ml.mem_add(full_text, ns=namespace)


def flagembedding_memory_search(query: str, namespace: str = "flagembedding", k: int = 3) -> list:
    """Search memory using FlagEmbedding query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def flagembedding_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[flagembedding] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
