"""Nango integration for OKtimas — API infrastructure framework support.

Provides OKtimas-native access to Nango's API infrastructure and user session management.
"""
from __future__ import annotations

import os
import warnings

_NANGO_AVAILABLE = False
try:
    import nango
    _NANGO_AVAILABLE = True
except Exception:
    _NANGO_AVAILABLE = False
    warnings.warn(
        "nango not installed. "
        "Install with: pip install nango"
    )

from brain import memory_layer as ml


def is_nango_available() -> bool:
    """Check if nango is available in the current environment."""
    return _NANGO_AVAILABLE


def get_nango_status() -> str:
    """Get status of nango integration."""
    if _NANGO_AVAILABLE:
        return "🟡 Nango available"
    return "⚪ Nango not installed"


def nango_get_info() -> dict:
    """Return Nango integration info for discovery/registry."""
    return {
        "name": "Nango",
        "available": _NANGO_AVAILABLE,
        "status": get_nango_status(),
        "capabilities": [
            "is_nango_available",
            "nango_memory_add",
            "nango_memory_search",
            "nango_record_output",
        ],
    }


def nango_memory_add(text: str, namespace: str = "nango") -> str:
    """Add memory using Nango format, but stored in OKTIMAS memory layer."""
    full_text = f"[nango] {text}"
    return ml.mem_add(full_text, ns=namespace)


def nango_memory_search(query: str, namespace: str = "nango", k: int = 3) -> list:
    """Search memory using Nango query format, using OKTIMAS memory layer."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def nango_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall (empire kernel compatible)."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[nango] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)