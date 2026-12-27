"""Pyomo integration for OKtimas — Optimization Modeling.

Provides OKtimas-native access to Pyomo's optimization modeling.
"""
from __future__ import annotations

import os
import warnings

_PYOMO_AVAILABLE = False
try:
    import pyomo
    _PYOMO_AVAILABLE = True
except Exception:
    _PYOMO_AVAILABLE = False
    warnings.warn(
        "pyomo not installed. "
        "Install with: pip install pyomo"
    )

from brain import memory_layer as ml


def is_pyomo_available() -> bool:
    """Check if pyomo is available."""
    return _PYOMO_AVAILABLE


def get_pyomo_status() -> str:
    """Get status of pyomo integration."""
    if _PYOMO_AVAILABLE:
        return "🟡 Pyomo available"
    return "⚪ Pyomo not installed"


def pyomo_memory_add(text: str, namespace: str = "pyomo") -> str:
    """Add memory using Pyomo format."""
    full_text = f"[pyomo] {text}"
    return ml.mem_add(full_text, ns=namespace)


def pyomo_memory_search(query: str, namespace: str = "pyomo", k: int = 3) -> list:
    """Search memory using Pyomo query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def pyomo_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[pyomo] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)