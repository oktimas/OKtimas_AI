"""Reflex integration for OKtimas — Framework.

Provides OKtimas-native access to Reflex's framework.
"""
from __future__ import annotations

import os
import warnings

_REFLEX_AVAILABLE = False
try:
    import reflex
    _REFLEX_AVAILABLE = True
except Exception:  # optional dep: ImportError + runtime loader errors:
    _REFLEX_AVAILABLE = False
    warnings.warn(
        "reflex not installed." " Install with: pip install reflex"
    )

from brain import memory_layer as ml


def is_reflex_available() -> bool:
    """Check if reflex is available."""
    return _REFLEX_AVAILABLE


def get_reflex_status() -> str:
    """Get status of reflex integration."""
    if _REFLEX_AVAILABLE:
        return "🟡 Reflex available"
    return "⚪ Reflex not installed"


def reflex_memory_add(text: str, namespace: str = "reflex") -> str:
    """Add memory using Reflex format."""
    full_text = f"[reflex] {text}"
    return ml.mem_add(full_text, ns=namespace)


def reflex_memory_search(query: str, namespace: str = "reflex", k: int = 3) -> list:
    """Search memory using Reflex query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def reflex_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[reflex] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
