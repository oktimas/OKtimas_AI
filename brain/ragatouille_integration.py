"""Ragatouille integration for OKtimas — RAG Inference.

Provides OKtimas-native access to Ragatouille's RAG inference.
"""
from __future__ import annotations

import os
import warnings

_RAGATOUILLE_AVAILABLE = False
try:
    import ragatouille
    _RAGATOUILLE_AVAILABLE = True
except Exception:  # optional dep: ImportError + runtime loader errors:
    _RAGATOUILLE_AVAILABLE = False
    warnings.warn(
        "ragatouille not installed. "
        "Install with: pip install ragatouille"
    )

from brain import memory_layer as ml


def is_ragatouille_available() -> bool:
    """Check if ragatouille is available."""
    return _RAGATOUILLE_AVAILABLE


def get_ragatouille_status() -> str:
    """Get status of ragatouille integration."""
    if _RAGATOUILLE_AVAILABLE:
        return "🟡 Ragatouille available"
    return "⚪ Ragatouille not installed"


def ragatouille_memory_add(text: str, namespace: str = "ragatouille") -> str:
    """Add memory using Ragatouille format."""
    full_text = f"[ragatouille] {text}"
    return ml.mem_add(full_text, ns=namespace)


def ragatouille_memory_search(query: str, namespace: str = "ragatouille", k: int = 3) -> list:
    """Search memory using Ragatouille query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def ragatouille_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[ragatouille] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
