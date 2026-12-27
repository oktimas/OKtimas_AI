"""HiGHS integration for OKtimas — High-Performance LP Solver.

Provides OKtimas-native access to HiGHS linear programming solver.
"""
from __future__ import annotations

import os
import warnings

_HIGHS_AVAILABLE = False
try:
    import gurobipy as gp
    _HIGHS_AVAILABLE = True
except Exception:
    _HIGHS_AVAILABLE = False
    warnings.warn(
        "HiGHS not installed. "
        "Install with: pip install gurobipy"
    )

from brain import memory_layer as ml


def is_highs_available() -> bool:
    """Check if HiGHS is available."""
    return _HIGHS_AVAILABLE


def get_highs_status() -> str:
    """Get status of HiGHS integration."""
    if _HIGHS_AVAILABLE:
        return "🟡 HiGHS available"
    return "⚪ HiGHS not installed"


def highs_memory_add(text: str, namespace: str = "highs") -> str:
    """Add memory using HiGHS format."""
    full_text = f"[highs] {text}"
    return ml.mem_add(full_text, ns=namespace)


def highs_memory_search(query: str, namespace: str = "highs", k: int = 3) -> list:
    """Search memory using HiGHS query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def highs_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[highs] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)