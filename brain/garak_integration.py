"""Garak integration for OKtimas — LLM Security.

Provides OKtimas-native access to Garak's LLM security testing.
"""
from __future__ import annotations

import os
import warnings

_GARAK_AVAILABLE = False
try:
    import garak
    _GARAK_AVAILABLE = True
except Exception:
    _GARAK_AVAILABLE = False
    warnings.warn(
        "garak not installed. "
        "Install with: pip install garak"
    )

from brain import memory_layer as ml


def is_garak_available() -> bool:
    """Check if garak is available."""
    return _GARAK_AVAILABLE


def get_garak_status() -> str:
    """Get status of garak integration."""
    if _GARAK_AVAILABLE:
        return "🟡 Garak available"
    return "⚪ Garak not installed"


def garak_memory_add(text: str, namespace: str = "garak") -> str:
    """Add memory using Garak format."""
    full_text = f"[garak] {text}"
    return ml.mem_add(full_text, ns=namespace)


def garak_memory_search(query: str, namespace: str = "garak", k: int = 3) -> list:
    """Search memory using Garak query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def garak_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[garak] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)


def garak_get_info() -> dict:
    """Return Garak integration info."""
    return {
        "name": "Garak",
        "repo": "https://github.com/NVIDIA/garak",
        "license": "Apache-2.0",
        "available": _GARAK_AVAILABLE,
        "capabilities": [
            "is_garak_available",
            "garak_memory_add",
            "garak_memory_search",
            "garak_record_output",
        ],
    }
