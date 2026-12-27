"""Helicone integration for OKtimas — LLM Observability.

Provides OKtimas-native access to Helicone's LLM observability.
"""
from __future__ import annotations

import os
import warnings

_HELICONE_AVAILABLE = False
try:
    import Helicone
    _HELICONE_AVAILABLE = True
except Exception:
    _HELICONE_AVAILABLE = False
    warnings.warn(
        "Helicone not installed. "
        "Install with: pip install Helicone"
    )

from brain import memory_layer as ml


def is_helicone_available() -> bool:
    """Check if Helicone is available."""
    return _HELICONE_AVAILABLE


def get_helicone_status() -> str:
    """Get status of Helicone integration."""
    if _HELICONE_AVAILABLE:
        return "🟡 Helicone available"
    return "⚪ Helicone not installed"


def helicone_memory_add(text: str, namespace: str = "helicone") -> str:
    """Add memory using Helicone format."""
    full_text = f"[helicone] {text}"
    return ml.mem_add(full_text, ns=namespace)


def helicone_memory_search(query: str, namespace: str = "helicone", k: int = 3) -> list:
    """Search memory using Helicone query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def helicone_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[helicone] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
