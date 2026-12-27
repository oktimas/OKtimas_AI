"""Evidently AI integration for OKtimas — ML Monitoring.

Provides OKtimas-native access to Evidently's ML monitoring.
"""
from __future__ import annotations

import os
import warnings

_EVIDENTLY_AVAILABLE = False
try:
    import evidently
    _EVIDENTLY_AVAILABLE = True
except Exception:
    _EVIDENTLY_AVAILABLE = False
    warnings.warn(
        "evidently not installed. "
        "Install with: pip install evidently"
    )

from brain import memory_layer as ml


def is_evidently_available() -> bool:
    """Check if evidently is available."""
    return _EVIDENTLY_AVAILABLE


def get_evidently_status() -> str:
    """Get status of evidently integration."""
    if _EVIDENTLY_AVAILABLE:
        return "🟡 Evidently available"
    return "⚪ Evidently not installed"


def evidently_memory_add(text: str, namespace: str = "evidently") -> str:
    """Add memory using Evidently format."""
    full_text = f"[evidently] {text}"
    return ml.mem_add(full_text, ns=namespace)


def evidently_memory_search(query: str, namespace: str = "evidently", k: int = 3) -> list:
    """Search memory using Evidently query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def evidently_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[evidently] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
