"""Casbin integration for OKtimas — Authorization support.

Provides OKtimas-native access to Casbin's authorization system.
"""
from __future__ import annotations

import os
import warnings

_CASBIN_AVAILABLE = False
try:
    import casbin
    _CASBIN_AVAILABLE = True
except Exception:
    _CASBIN_AVAILABLE = False
    warnings.warn(
        "casbin not installed. "
        "Install with: pip install casbin"
    )

from brain import memory_layer as ml


def is_casbin_available() -> bool:
    """Check if casbin is available."""
    return _CASBIN_AVAILABLE


def get_casbin_status() -> str:
    """Get status of casbin integration."""
    if _CASBIN_AVAILABLE:
        return "🟡 Casbin available"
    return "⚪ Casbin not installed"


def casbin_get_info() -> dict:
    """Return Casbin integration info for discovery/registry."""
    return {
        "name": "Casbin",
        "repo": "https://github.com/apache/casbin",
        "license": "Apache-2.0",
        "available": _CASBIN_AVAILABLE,
        "status": get_casbin_status(),
        "capabilities": [
            "is_casbin_available",
            "casbin_memory_add",
            "casbin_memory_search",
            "casbin_record_output",
        ],
    }


def casbin_memory_add(text: str, namespace: str = "casbin") -> str:
    """Add memory using Casbin format."""
    full_text = f"[casbin] {text}"
    return ml.mem_add(full_text, ns=namespace)


def casbin_memory_search(query: str, namespace: str = "casbin", k: int = 3) -> list:
    """Search memory using Casbin query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def casbin_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[casbin] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
