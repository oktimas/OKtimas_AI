"""Langfuse integration for OKtimas — Observability support.

Provides OKtimas-native access to Langfuse's observability platform.
"""
from __future__ import annotations

import os
import warnings

_LANGFUSE_AVAILABLE = False
try:
    import langfuse
    _LANGFUSE_AVAILABLE = True
except Exception:
    _LANGFUSE_AVAILABLE = False
    warnings.warn(
        "langfuse not installed. "
        "Install with: pip install langfuse"
    )

from brain import memory_layer as ml


def is_langfuse_available() -> bool:
    """Check if langfuse is available."""
    return _LANGFUSE_AVAILABLE


def get_langfuse_status() -> str:
    """Get status of langfuse integration."""
    if _LANGFUSE_AVAILABLE:
        return "🟡 Langfuse available"
    return "⚪ Langfuse not installed"


def langfuse_get_info() -> dict:
    """Return Langfuse integration info for discovery/registry."""
    return {
        "name": "Langfuse",
        "repo": "https://github.com/langfuse/langfuse",
        "license": "MIT",
        "available": _LANGFUSE_AVAILABLE,
        "status": get_langfuse_status(),
        "capabilities": [
            "is_langfuse_available",
            "langfuse_memory_add",
            "langfuse_memory_search",
            "langfuse_record_output",
        ],
    }


def langfuse_memory_add(text: str, namespace: str = "langfuse") -> str:
    """Add memory using Langfuse format."""
    full_text = f"[langfuse] {text}"
    return ml.mem_add(full_text, ns=namespace)


def langfuse_memory_search(query: str, namespace: str = "langfuse", k: int = 3) -> list:
    """Search memory using Langfuse query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def langfuse_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[langfuse] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
