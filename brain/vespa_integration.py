"""Vespa integration for OKtimas — Search & AI.

Provides OKtimas-native access to Vespa's search and AI engine.
"""
from __future__ import annotations

import os
import warnings

_VESPA_AVAILABLE = False
try:
    import vespa
    _VESPA_AVAILABLE = True
except Exception:  # optional dep: ImportError + runtime loader errors:
    _VESPA_AVAILABLE = False
    warnings.warn(
        "vespa not installed. "
        "Install with: pip install vespa"
    )

from brain import memory_layer as ml


def is_vespa_available() -> bool:
    """Check if vespa is available."""
    return _VESPA_AVAILABLE


def get_vespa_status() -> str:
    """Get status of vespa integration."""
    if _VESPA_AVAILABLE:
        return "🟡 Vespa available"
    return "⚪ Vespa not installed"


def vespa_memory_add(text: str, namespace: str = "vespa") -> str:
    """Add memory using Vespa format."""
    full_text = f"[vespa] {text}"
    return ml.mem_add(full_text, ns=namespace)


def vespa_memory_search(query: str, namespace: str = "vespa", k: int = 3) -> list:
    """Search memory using Vespa query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def vespa_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[vespa] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
