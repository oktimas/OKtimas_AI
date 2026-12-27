"""Prefect integration for OKtimas — Workflow Orchestration.

Provides OKtimas-native access to Prefect's workflow orchestration.
"""
from __future__ import annotations

import os
import warnings

_PREFECT_AVAILABLE = False
try:
    import prefect
    _PREFECT_AVAILABLE = True
except Exception:
    _PREFECT_AVAILABLE = False
    warnings.warn(
        "prefect not installed. "
        "Install with: pip install prefect"
    )

from brain import memory_layer as ml


def is_prefect_available() -> bool:
    """Check if prefect is available."""
    return _PREFECT_AVAILABLE


def get_prefect_status() -> str:
    """Get status of prefect integration."""
    if _PREFECT_AVAILABLE:
        return "🟡 Prefect available"
    return "⚪ Prefect not installed"


def prefect_memory_add(text: str, namespace: str = "prefect") -> str:
    """Add memory using Prefect format."""
    full_text = f"[prefect] {text}"
    return ml.mem_add(full_text, ns=namespace)


def prefect_memory_search(query: str, namespace: str = "prefect", k: int = 3) -> list:
    """Search memory using Prefect query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def prefect_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[prefect] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
