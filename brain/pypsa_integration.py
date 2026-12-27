"""PyPSA integration for OKtimas — Python Power System Analysis support.

Provides OKtimas-native access to PyPSA's power systems modeling framework.
"""
from __future__ import annotations

import os
import warnings

_PYPSA_AVAILABLE = False
try:
    import pypsa
    _PYPSA_AVAILABLE = True
except Exception:
    _PYPSA_AVAILABLE = False
    warnings.warn(
        "pypsa not installed. "
        "Install with: pip install pypsa"
    )

from brain import memory_layer as ml


def is_pypsa_available() -> bool:
    """Check if pypsa is available."""
    return _PYPSA_AVAILABLE


def get_pypsa_status() -> str:
    """Get status of pypsa integration."""
    if _PYPSA_AVAILABLE:
        return "🟡 PyPSA available"
    return "⚪ PyPSA not installed"


def pypsa_memory_add(text: str, namespace: str = "pypsa") -> str:
    """Add memory using PyPSA format."""
    full_text = f"[pypsa] {text}"
    return ml.mem_add(full_text, ns=namespace)


def pypsa_memory_search(query: str, namespace: str = "pypsa", k: int = 3) -> list:
    """Search memory using PyPSA query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def pypsa_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[pypsa] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)