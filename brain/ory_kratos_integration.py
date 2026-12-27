"""Ory Kratos integration for OKtimas — Identity management support.

Provides OKtimas-native access to Ory Kratos's identity management.
"""
from __future__ import annotations

import os
import warnings

_ORY_KRATOS_AVAILABLE = False
try:
    import ory_kratos
    _ORY_KRATOS_AVAILABLE = True
except Exception:
    _ORY_KRATOS_AVAILABLE = False
    warnings.warn(
        "ory-kratos not installed. "
        "Install with: pip install ory-kratos"
    )

from brain import memory_layer as ml


def is_ory_kratos_available() -> bool:
    """Check if ory-kratos is available."""
    return _ORY_KRATOS_AVAILABLE


def get_ory_kratos_status() -> str:
    """Get status of ory-kratos integration."""
    if _ORY_KRATOS_AVAILABLE:
        return "🟡 Ory Kratos available"
    return "⚪ Ory Kratos not installed"


def ory_kratos_get_info() -> dict:
    """Return Ory Kratos integration info for discovery/registry."""
    return {
        "name": "Ory Kratos",
        "available": _ORY_KRATOS_AVAILABLE,
        "status": get_ory_kratos_status(),
        "capabilities": [
            "is_ory_kratos_available",
            "ory_kratos_memory_add",
            "ory_kratos_memory_search",
            "ory_kratos_record_output",
        ],
    }


def ory_kratos_memory_add(text: str, namespace: str = "ory_kratos") -> str:
    """Add memory using Ory Kratos format."""
    full_text = f"[ory_kratos] {text}"
    return ml.mem_add(full_text, ns=namespace)


def ory_kratos_memory_search(query: str, namespace: str = "ory_kratos", k: int = 3) -> list:
    """Search memory using Ory Kratos query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def ory_kratos_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[ory_kratos] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
