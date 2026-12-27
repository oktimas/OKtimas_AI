"""Pipedream integration for OKtimas — workflow automation and APIs support.

Provides OKtimas-native access to Pipedream's workflow automation and API connectivity.
"""
from __future__ import annotations

import os
import warnings

_PIPELINE_AVAILABLE = False
try:
    import pipedream
    _PIPELINE_AVAILABLE = True
except Exception:
    _PIPELINE_AVAILABLE = False
    warnings.warn(
        "pipedream not installed. "
        "Install with: pip install pipedream"
    )

from brain import memory_layer as ml


def is_pipedream_available() -> bool:
    """Check if pipedream is available in the current environment."""
    return _PIPELINE_AVAILABLE


def get_pipedream_status() -> str:
    """Get status of pipedream integration."""
    if _PIPELINE_AVAILABLE:
        return "🟡 Pipedream available"
    return "⚪ Pipedream not installed"


def pipedream_get_info() -> dict:
    """Return Pipedream integration info for discovery/registry."""
    return {
        "name": "Pipedream",
        "available": _PIPELINE_AVAILABLE,
        "status": get_pipedream_status(),
        "capabilities": [
            "is_pipedream_available",
            "pipedream_memory_add",
            "pipedream_memory_search",
            "pipedream_record_output",
        ],
    }


def pipedream_memory_add(text: str, namespace: str = "pipedream") -> str:
    """Add memory using Pipedream format, but stored in OKTIMAS memory layer."""
    full_text = f"[pipedream] {text}"
    return ml.mem_add(full_text, ns=namespace)


def pipedream_memory_search(query: str, namespace: str = "pipedream", k: int = 3) -> list:
    """Search memory using Pipedream query format, using OKTIMAS memory layer."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def pipedream_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall (empire kernel compatible)."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[pipedream] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)