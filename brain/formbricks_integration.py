"""Formbricks integration for OKtimas — Form Analytics.

Provides OKtimas-native access to Formbricks's form analytics.
"""
from __future__ import annotations

import os
import warnings

_FORMBRICKS_AVAILABLE = False
try:
    import formbricks
    _FORMBRICKS_AVAILABLE = True
except Exception:
    _FORMBRICKS_AVAILABLE = False
    warnings.warn(
        "formbricks not installed. "
        "Install with: pip install formbricks"
    )

from brain import memory_layer as ml


def is_formbricks_available() -> bool:
    """Check if formbricks is available."""
    return _FORMBRICKS_AVAILABLE


def get_formbricks_status() -> str:
    """Get status of formbricks integration."""
    if _FORMBRICKS_AVAILABLE:
        return "🟡 Formbricks available"
    return "⚪ Formbricks not installed"


def formbricks_memory_add(text: str, namespace: str = "formbricks") -> str:
    """Add memory using Formbricks format."""
    full_text = f"[formbricks] {text}"
    return ml.mem_add(full_text, ns=namespace)


def formbricks_memory_search(query: str, namespace: str = "formbricks", k: int = 3) -> list:
    """Search memory using Formbricks query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def formbricks_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[formbricks] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
