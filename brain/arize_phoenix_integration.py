"""Arize Phoenix integration for OKtimas — Observability support.

Provides OKtimas-native access to Arize Phoenix's observability platform.
"""
from __future__ import annotations

import os
import warnings

_ARIZE_PHOENIX_AVAILABLE = False
try:
    import arize_phoenix
    _ARIZE_PHOENIX_AVAILABLE = True
except Exception:
    _ARIZE_PHOENIX_AVAILABLE = False
    warnings.warn(
        "arize-phoenix not installed. "
        "Install with: pip install arize-phoenix"
    )

from brain import memory_layer as ml


def is_arize_phoenix_available() -> bool:
    """Check if arize-phoenix is available."""
    return _ARIZE_PHOENIX_AVAILABLE


def get_arize_phoenix_status() -> str:
    """Get status of arize-phoenix integration."""
    if _ARIZE_PHOENIX_AVAILABLE:
        return "Arize Phoenix available"
    return "Arize Phoenix not installed"


def arize_phoenix_get_info() -> dict:
    """Return Arize Phoenix integration info for discovery/registry."""
    return {
        "name": "Arize Phoenix",
        "repo": "https://github.com/Arize-ai/phoenix",
        "license": "Elastic-2.0",
        "available": _ARIZE_PHOENIX_AVAILABLE,
        "status": get_arize_phoenix_status(),
        "capabilities": [
            "is_arize_phoenix_available",
            "arize_phoenix_memory_add",
            "arize_phoenix_memory_search",
            "arize_phoenix_record_output",
        ],
    }


def arize_phoenix_memory_add(text: str, namespace: str = "arize_phoenix") -> str:
    """Add memory using Arize Phoenix format."""
    full_text = f"[arize_phoenix] {text}"
    return ml.mem_add(full_text, ns=namespace)


def arize_phoenix_memory_search(query: str, namespace: str = "arize_phoenix", k: int = 3) -> list:
    """Search memory using Arize Phoenix query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def arize_phoenix_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[arize_phoenix] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
