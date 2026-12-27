"""MATPOWER integration for OKtimas — Power System Analysis.

Provides OKtimas-native access to MATPOWER's power system analysis tools.
"""
from __future__ import annotations

import os
import warnings

_MATPOWER_AVAILABLE = False
try:
    import pmpower as pm
    _MATPOWER_AVAILABLE = True
except Exception:
    _MATPOWER_AVAILABLE = False
    warnings.warn(
        "matpower not installed. "
        "Install with: pip install matpower"
    )

from brain import memory_layer as ml


def is_matpower_available() -> bool:
    """Check if matpower is available."""
    return _MATPOWER_AVAILABLE


def get_matpower_status() -> str:
    """Get status of matpower integration."""
    if _MATPOWER_AVAILABLE:
        return "🟡 MATPOWER available"
    return "⚪ MATPOWER not installed"


def matpower_memory_add(text: str, namespace: str = "matpower") -> str:
    """Add memory using MATPOWER format."""
    full_text = f"[matpower] {text}"
    return ml.mem_add(full_text, ns=namespace)


def matpower_memory_search(query: str, namespace: str = "matpower", k: int = 3) -> list:
    """Search memory using MATPOWER query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def matpower_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[matpower] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)