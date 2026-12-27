"""Giskard integration for OKtimas — AI Testing.

Provides OKtimas-native access to Giskard's AI testing.
"""
from __future__ import annotations

import os
import warnings

_GISKARD_AVAILABLE = False
try:
    import giskard
    _GISKARD_AVAILABLE = True
except Exception:  # optional dep: ImportError + runtime loader errors:
    _GISKARD_AVAILABLE = False
    warnings.warn(
        "giskard not installed. Install with: pip install giskard-ai"
    )

from brain import memory_layer as ml

def is_giskard_available() -> bool:
    """Check if giskard is available."""
    return _GISKARD_AVAILABLE

def get_giskard_status() -> str:
    """Get status of giskard integration."""
    if _GISKARD_AVAILABLE:
        return "🟡 Giskard available"
    return "⚪ Giskard not installed"

def giskard_memory_add(text: str, namespace: str = "giskard") -> str:
    """Add memory using Giskard format."""
    full_text = f"[giskard] {text}"
    return ml.mem_add(full_text, ns=namespace)

def giskard_memory_search(query: str, namespace: str = "giskard", k: int = 3) -> list:
    """Search memory using Giskard query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows

def giskard_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[giskard] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
