"""Cedar integration for OKtimas — Policy language support.

Provides OKtimas-native access to Cedar's policy language.
"""
from __future__ import annotations

import os
import warnings

_CEDAR_AVAILABLE = False
try:
    import cedar
    _CEDAR_AVAILABLE = True
except Exception:
    _CEDAR_AVAILABLE = False
    warnings.warn(
        "cedar not installed. "
        "Install with: pip install cedar"
    )

from brain import memory_layer as ml


def is_cedar_available() -> bool:
    """Check if cedar is available."""
    return _CEDAR_AVAILABLE


def get_cedar_status() -> str:
    """Get status of cedar integration."""
    if _CEDAR_AVAILABLE:
        return "🟡 Cedar available"
    return "⚪ Cedar not installed"


def cedar_get_info() -> dict:
    """Return Cedar integration info for discovery/registry."""
    return {
        "name": "Cedar",
        "available": _CEDAR_AVAILABLE,
        "status": get_cedar_status(),
        "capabilities": [
            "is_cedar_available",
            "cedar_memory_add",
            "cedar_memory_search",
            "cedar_record_output",
        ],
    }


def cedar_memory_add(text: str, namespace: str = "cedar") -> str:
    """Add memory using Cedar format."""
    full_text = f"[cedar] {text}"
    return ml.mem_add(full_text, ns=namespace)


def cedar_memory_search(query: str, namespace: str = "cedar", k: int = 3) -> list:
    """Search memory using Cedar query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def cedar_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[cedar] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
