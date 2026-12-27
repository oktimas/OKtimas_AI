"""Apache Superset integration for OKtimas — Business Intelligence.

Provides OKtimas-native access to Apache Superset's business intelligence.
"""
from __future__ import annotations

import os
import warnings

_SUPERSET_AVAILABLE = False
try:
    import superset
    _SUPERSET_AVAILABLE = True
except Exception:
    _SUPERSET_AVAILABLE = False
    warnings.warn(
        "apache superset not installed. "
        "Install with: pip install apache-superset"
    )

from brain import memory_layer as ml


def is_superset_available() -> bool:
    """Check if apache superset is available."""
    return _SUPERSET_AVAILABLE


def get_superset_status() -> str:
    """Get status of superset integration."""
    if _SUPERSET_AVAILABLE:
        return "🟡 Apache Superset available"
    return "⚪ Apache Superset not installed"


def superset_memory_add(text: str, namespace: str = "superset") -> str:
    """Add memory using Superset format."""
    full_text = f"[superset] {text}"
    return ml.mem_add(full_text, ns=namespace)


def superset_memory_search(query: str, namespace: str = "superset", k: int = 3) -> list:
    """Search memory using Superset query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def superset_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[superset] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
