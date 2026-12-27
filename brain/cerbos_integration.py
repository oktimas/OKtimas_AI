"""Cerbos integration for OKtimas — Access control support.

Provides OKtimas-native access to Cerbos's access control system.
"""
from __future__ import annotations

import os
import warnings

_CERBOS_AVAILABLE = False
try:
    import cerbos
    _CERBOS_AVAILABLE = True
except Exception:
    _CERBOS_AVAILABLE = False
    warnings.warn(
        "cerbos not installed. "
        "Install with: pip install cerbos"
    )

from brain import memory_layer as ml


def is_cerbos_available() -> bool:
    """Check if cerbos is available."""
    return _CERBOS_AVAILABLE


def get_cerbos_status() -> str:
    """Get status of cerbos integration."""
    if _CERBOS_AVAILABLE:
        return "🟡 Cerbos available"
    return "⚪ Cerbos not installed"


def cerbos_get_info() -> dict:
    """Return Cerbos integration info for discovery/registry."""
    return {
        "name": "Cerbos",
        "available": _CERBOS_AVAILABLE,
        "status": get_cerbos_status(),
        "capabilities": [
            "is_cerbos_available",
            "cerbos_memory_add",
            "cerbos_memory_search",
            "cerbos_record_output",
        ],
    }


def cerbos_memory_add(text: str, namespace: str = "cerbos") -> str:
    """Add memory using Cerbos format."""
    full_text = f"[cerbos] {text}"
    return ml.mem_add(full_text, ns=namespace)


def cerbos_memory_search(query: str, namespace: str = "cerbos", k: int = 3) -> list:
    """Search memory using Cerbos query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def cerbos_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[cerbos] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
