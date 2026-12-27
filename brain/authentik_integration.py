"""Authentik integration for OKtimas — Identity management support.

Provides OKtimas-native access to Authentik's identity management.
"""
from __future__ import annotations

import os
import warnings

_AUTHENTIK_AVAILABLE = False
try:
    import authentik
    _AUTHENTIK_AVAILABLE = True
except Exception:
    _AUTHENTIK_AVAILABLE = False
    warnings.warn(
        "authentik not installed. "
        "Install with: pip install authentik"
    )

from brain import memory_layer as ml


def is_authentik_available() -> bool:
    """Check if authentik is available."""
    return _AUTHENTIK_AVAILABLE


def get_authentik_status() -> str:
    """Get status of authentik integration."""
    if _AUTHENTIK_AVAILABLE:
        return "🟡 Authentik available"
    return "⚪ Authentik not installed"


def authentik_get_info() -> dict:
    """Return Authentik integration info for discovery/registry."""
    return {
        "name": "Authentik",
        "available": _AUTHENTIK_AVAILABLE,
        "status": get_authentik_status(),
        "capabilities": [
            "is_authentik_available",
            "authentik_memory_add",
            "authentik_memory_search",
            "authentik_record_output",
        ],
    }


def authentik_memory_add(text: str, namespace: str = "authentik") -> str:
    """Add memory using Authentik format."""
    full_text = f"[authentik] {text}"
    return ml.mem_add(full_text, ns=namespace)


def authentik_memory_search(query: str, namespace: str = "authentik", k: int = 3) -> list:
    """Search memory using Authentik query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def authentik_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[authentik] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
