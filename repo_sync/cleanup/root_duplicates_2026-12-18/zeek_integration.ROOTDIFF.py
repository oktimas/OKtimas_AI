"""Zeek integration for OKtimas — Network Security Monitoring.

Provides OKtimas-native access to Zeek network security monitoring.
"""
from __future__ import annotations

import os
import warnings

_ZEEK_AVAILABLE = False
try:
    import zeek
    _ZEEK_AVAILABLE = True
except Exception:
    _ZEEK_AVAILABLE = False
    warnings.warn(
        "zeek not installed. "
        "Install with: pip install zeek"
    )

from brain import memory_layer as ml


def is_zeek_available() -> bool:
    """Check if zeek is available."""
    return _ZEEK_AVAILABLE


def get_zeek_status() -> str:
    """Get status of zeek integration."""
    if _ZEEK_AVAILABLE:
        return "🟡 Zeek available"
    return "⚪ Zeek not installed"


def zeek_memory_add(text: str, namespace: str = "zeek") -> str:
    """Add memory using Zeek format."""
    full_text = f"[zeek] {text}"
    return ml.mem_add(full_text, ns=namespace)


def zeek_memory_search(query: str, namespace: str = "zeek", k: int = 3) -> list:
    """Search memory using Zeek query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def zeek_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[zeek] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)