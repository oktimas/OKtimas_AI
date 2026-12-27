"""Perplexica integration for OKtimas — AI Search.

Provides OKtimas-native access to Perplexica's AI search.
"""
from __future__ import annotations

import os
import warnings

_PERPLEXICA_AVAILABLE = False
try:
    import perplexica
    _PERPLEXICA_AVAILABLE = True
except Exception:  # optional dep: ImportError + runtime loader errors:
    _PERPLEXICA_AVAILABLE = False
    warnings.warn(
        "perplexica not installed." " Install with: pip install perplexica"
    )

from brain import memory_layer as ml


def is_perplexica_available() -> bool:
    """Check if perplexica is available."""
    return _PERPLEXICA_AVAILABLE


def get_perplexica_status() -> str:
    """Get status of perplexica integration."""
    if _PERPLEXICA_AVAILABLE:
        return "🟡 Perplexica available"
    return "⚪ Perplexica not installed"


def perplexica_memory_add(text: str, namespace: str = "perplexica") -> str:
    """Add memory using Perplexica format."""
    full_text = f"[perplexica] {text}"
    return ml.mem_add(full_text, ns=namespace)


def perplexica_memory_search(query: str, namespace: str = "perplexica", k: int = 3) -> list:
    """Search memory using Perplexica query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def perplexica_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[perplexica] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
