"""OPA integration for OKtimas — Open Policy Agent support.

Provides OKtimas-native access to Open Policy Agent policy evaluation.
"""
from __future__ import annotations

import os
import warnings

_OPA_AVAILABLE = False
try:
    import opa
    _OPA_AVAILABLE = True
except Exception:
    _OPA_AVAILABLE = False
    warnings.warn(
        "opa not installed. "
        "Install with: pip install opa"
    )

from brain import memory_layer as ml


def is_opa_available() -> bool:
    """Check if opa is available."""
    return _OPA_AVAILABLE


def get_opa_status() -> str:
    """Get status of opa integration."""
    if _OPA_AVAILABLE:
        return "🟡 OPA available"
    return "⚪ OPA not installed"


def opa_get_info() -> dict:
    """Return OPA integration info for discovery/registry."""
    return {
        "name": "Open Policy Agent (OPA)",
        "repo": "https://github.com/open-policy-agent/opa",
        "license": "Apache-2.0",
        "available": _OPA_AVAILABLE,
        "status": get_opa_status(),
        "capabilities": [
            "is_opa_available",
            "opa_memory_add",
            "opa_memory_search",
            "opa_record_output",
        ],
    }


def opa_memory_add(text: str, namespace: str = "opa") -> str:
    """Add memory using OPA format."""
    full_text = f"[opa] {text}"
    return ml.mem_add(full_text, ns=namespace)


def opa_memory_search(query: str, namespace: str = "opa", k: int = 3) -> list:
    """Search memory using OPA query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def opa_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[opa] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
