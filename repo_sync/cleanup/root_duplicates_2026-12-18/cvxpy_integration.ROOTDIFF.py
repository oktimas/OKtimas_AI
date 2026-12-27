"""CVXPY integration for OKtimas — Convex Optimization.

Provides OKtimas-native access to CVXPY's convex optimization.
"""
from __future__ import annotations

import os
import warnings

_CVXPY_AVAILABLE = False
try:
    import cvxpy
    _CVXPY_AVAILABLE = True
except Exception:
    _CVXPY_AVAILABLE = False
    warnings.warn(
        "cvxpy not installed. "
        "Install with: pip install cvxpy"
    )

from brain import memory_layer as ml


def is_cvxpy_available() -> bool:
    """Check if cvxpy is available."""
    return _CVXPY_AVAILABLE


def get_cvxpy_status() -> str:
    """Get status of cvxpy integration."""
    if _CVXPY_AVAILABLE:
        return "🟡 CVXPY available"
    return "⚪ CVXPY not installed"


def cvxpy_memory_add(text: str, namespace: str = "cvxpy") -> str:
    """Add memory using CVXPY format."""
    full_text = f"[cvxpy] {text}"
    return ml.mem_add(full_text, ns=namespace)


def cvxpy_memory_search(query: str, namespace: str = "cvxpy", k: int = 3) -> list:
    """Search memory using CVXPY query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def cvxpy_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[cvxpy] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)