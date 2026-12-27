"""OpenLLMetry integration for OKtimas — Tracing.

Provides OKtimas-native access to OpenLLMetry's tracing.
"""
from __future__ import annotations

import os
import warnings

_OPENLLMETRY_AVAILABLE = False
try:
    import openllmetry
    _OPENLLMETRY_AVAILABLE = True
except Exception:
    _OPENLLMETRY_AVAILABLE = False
    warnings.warn(
        "openllmetry not installed. "
        "Install with: pip install openllmetry"
    )

from brain import memory_layer as ml


def is_openllmetry_available() -> bool:
    """Check if openllmetry is available."""
    return _OPENLLMETRY_AVAILABLE


def get_openllmetry_status() -> str:
    """Get status of openllmetry integration."""
    if _OPENLLMETRY_AVAILABLE:
        return "🟡 OpenLLMetry available"
    return "⚪ OpenLLMetry not installed"


def openllmetry_memory_add(text: str, namespace: str = "openllmetry") -> str:
    """Add memory using OpenLLMetry format."""
    full_text = f"[openllmetry] {text}"
    return ml.mem_add(full_text, ns=namespace)


def openllmetry_memory_search(query: str, namespace: str = "openllmetry", k: int = 3) -> list:
    """Search memory using OpenLLMetry query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def openllmetry_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[openllmetry] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
