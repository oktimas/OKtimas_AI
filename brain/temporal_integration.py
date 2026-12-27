"""Temporal integration for OKtimas — Distributed Orchestration.

Provides OKtimas-native access to Temporal's distributed orchestration.
"""
from __future__ import annotations

import os
import warnings

_TEMPORAL_AVAILABLE = False
try:
    import temporal
    _TEMPORAL_AVAILABLE = True
except Exception:
    _TEMPORAL_AVAILABLE = False
    warnings.warn(
        "temporal not installed. "
        "Install with: pip install temporal"
    )

from brain import memory_layer as ml


def is_temporal_available() -> bool:
    """Check if temporal is available."""
    return _TEMPORAL_AVAILABLE


def get_temporal_status() -> str:
    """Get status of temporal integration."""
    if _TEMPORAL_AVAILABLE:
        return "🟡 Temporal available"
    return "⚪ Temporal not installed"


def temporal_memory_add(text: str, namespace: str = "temporal") -> str:
    """Add memory using Temporal format."""
    full_text = f"[temporal] {text}"
    return ml.mem_add(full_text, ns=namespace)


def temporal_memory_search(query: str, namespace: str = "temporal", k: int = 3) -> list:
    """Search memory using Temporal query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def temporal_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[temporal] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)


def temporal_get_info() -> dict:
    """Return Temporal integration info."""
    return {
        "name": "Temporal",
        "repo": "https://github.com/temporalio/temporal",
        "sdk_repo": "https://github.com/temporalio/sdk-python",
        "license": "MIT",
        "available": _TEMPORAL_AVAILABLE,
        "server_reachable": None,
        "capabilities": [
            "temporal_sdk_execute_workflow",
            "is_temporal_available",
            "temporal_memory_add",
            "temporal_memory_search",
            "temporal_record_output",
        ],
    }
