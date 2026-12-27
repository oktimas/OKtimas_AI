"""Seaborn integration for OKtimas — Statistics.

Provides OKtimas-native access to Seaborn's statistics.
"""
from __future__ import annotations

import os
import warnings

_SEABORN_AVAILABLE = False
try:
    import seaborn
    _SEABORN_AVAILABLE = True
except Exception:  # optional dep: ImportError + runtime loader errors:
    _SEABORN_AVAILABLE = False
    warnings.warn(
        "seaborn not installed." " Install with: pip install seaborn"
    )

from brain import memory_layer as ml


def is_seaborn_available() -> bool:
    """Check if seaborn is available."""
    return _SEABORN_AVAILABLE


def get_seaborn_status() -> str:
    """Get status of seaborn integration."""
    if _SEABORN_AVAILABLE:
        return "🟡 Seaborn available"
    return "⚪ Seaborn not installed"


def seaborn_memory_add(text: str, namespace: str = "seaborn") -> str:
    """Add memory using Seaborn format."""
    full_text = f"[seaborn] {text}"
    return ml.mem_add(full_text, ns=namespace)


def seaborn_memory_search(query: str, namespace: str = "seaborn", k: int = 3) -> list:
    """Search memory using Seaborn query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def seaborn_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[seaborn] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
