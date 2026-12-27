"""Chainlit integration for OKtimas — CLI AI chat framework support.

Provides OKtimas-native access to Chainlit's CLI AI chat framework.
"""
from __future__ import annotations

import os
import warnings

_CHAINLIT_AVAILABLE = False
try:
    import chainlit
    _CHAINLIT_AVAILABLE = True
except Exception:
    _CHAINLIT_AVAILABLE = False
    warnings.warn(
        "chainlit not installed. "
        "Install with: pip install chainlit"
    )

from brain import memory_layer as ml


def is_chainlit_available() -> bool:
    """Check if chainlit is available."""
    return _CHAINLIT_AVAILABLE


def get_chainlit_status() -> str:
    """Get status of chainlit integration."""
    if _CHAINLIT_AVAILABLE:
        return "🟡 Chainlit available"
    return "⚪ Chainlit not installed"


def chainlit_get_info() -> dict:
    """Return Chainlit integration info for discovery/registry."""
    return {
        "name": "Chainlit",
        "available": _CHAINLIT_AVAILABLE,
        "status": get_chainlit_status(),
        "capabilities": [
            "is_chainlit_available",
            "chainlit_memory_add",
            "chainlit_memory_search",
            "chainlit_record_output",
        ],
    }


def chainlit_memory_add(text: str, namespace: str = "chainlit") -> str:
    """Add memory using Chainlit format."""
    full_text = f"[chainlit] {text}"
    return ml.mem_add(full_text, ns=namespace)


def chainlit_memory_search(query: str, namespace: str = "chainlit", k: int = 3) -> list:
    """Search memory using Chainlit query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def chainlit_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[chainlit] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)