"""Keycloak integration for OKtimas — Identity management support.

Provides OKtimas-native access to Keycloak's identity management.
"""
from __future__ import annotations

import os
import warnings

_KEYCLOAK_AVAILABLE = False
try:
    import keycloak
    _KEYCLOAK_AVAILABLE = True
except Exception:
    _KEYCLOAK_AVAILABLE = False
    warnings.warn(
        "keycloak not installed. "
        "Install with: pip install keycloak"
    )

from brain import memory_layer as ml


def is_keycloak_available() -> bool:
    """Check if keycloak is available."""
    return _KEYCLOAK_AVAILABLE


def get_keycloak_status() -> str:
    """Get status of keycloak integration."""
    if _KEYCLOAK_AVAILABLE:
        return "🟡 Keycloak available"
    return "⚪ Keycloak not installed"


def keycloak_get_info() -> dict:
    """Return Keycloak integration info for discovery/registry."""
    return {
        "name": "Keycloak",
        "repo": "https://github.com/keycloak/keycloak",
        "license": "Apache-2.0",
        "available": _KEYCLOAK_AVAILABLE,
        "status": get_keycloak_status(),
        "capabilities": [
            "is_keycloak_available",
            "keycloak_memory_add",
            "keycloak_memory_search",
            "keycloak_record_output",
        ],
    }


def keycloak_memory_add(text: str, namespace: str = "keycloak") -> str:
    """Add memory using Keycloak format."""
    full_text = f"[keycloak] {text}"
    return ml.mem_add(full_text, ns=namespace)


def keycloak_memory_search(query: str, namespace: str = "keycloak", k: int = 3) -> list:
    """Search memory using Keycloak query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def keycloak_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[keycloak] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
