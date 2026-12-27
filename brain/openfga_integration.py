"""OpenFGA integration for OKtimas — Access control support.

Provides OKtimas-native access to OpenFGA's access control system.
"""
from __future__ import annotations

import os
import warnings

_OPENFGA_AVAILABLE = False
try:
    import openfga
    _OPENFGA_AVAILABLE = True
except Exception:
    _OPENFGA_AVAILABLE = False
    warnings.warn(
        "openfga not installed. "
        "Install with: pip install openfga"
    )

from brain import memory_layer as ml


def is_openfga_available() -> bool:
    """Check if openfga is available."""
    return _OPENFGA_AVAILABLE


def get_openfga_status() -> str:
    """Get status of openfga integration."""
    if _OPENFGA_AVAILABLE:
        return "🟡 OpenFGA available"
    return "⚪ OpenFGA not installed"


def openfga_get_info() -> dict:
    """Return Openfga integration info for discovery/registry."""
    return {
        "name": "Openfga",
        "available": _OPENFGA_AVAILABLE,
        "status": get_openfga_status(),
        "capabilities": [
            "is_openfga_available",
            "openfga_memory_add",
            "openfga_memory_search",
            "openfga_record_output",
        ],
    }


def openfga_memory_add(text: str, namespace: str = "openfga") -> str:
    """Add memory using OpenFGA format."""
    full_text = f"[openfga] {text}"
    return ml.mem_add(full_text, ns=namespace)


def openfga_memory_search(query: str, namespace: str = "openfga", k: int = 3) -> list:
    """Search memory using OpenFGA query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def openfga_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[openfga] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
