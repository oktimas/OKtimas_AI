"""Skyvern integration for OKtimas — AI vision and automation support.

Provides OKtimas-native access to Skyvern's AI vision and computer capabilities.
"""
from __future__ import annotations

import os
import warnings

_SKYVERN_AVAILABLE = False
try:
    import skyvern
    _SKYVERN_AVAILABLE = True
except Exception:
    _SKYVERN_AVAILABLE = False
    warnings.warn(
        "skyvern not installed. "
        "Install with: pip install skyvern"
    )

from brain import memory_layer as ml


def is_skyvern_available() -> bool:
    """Check if skyvern is available in the current environment."""
    return _SKYVERN_AVAILABLE


def get_skyvern_status() -> str:
    """Get status of skyvern integration."""
    if _SKYVERN_AVAILABLE:
        return "🟡 Skyvern available"
    return "⚪ Skyvern not installed"


def skyvern_get_info() -> dict:
    """Return Skyvern integration info for discovery/registry."""
    return {
        "name": "Skyvern",
        "available": _SKYVERN_AVAILABLE,
        "status": get_skyvern_status(),
        "capabilities": [
            "is_skyvern_available",
            "skyvern_memory_add",
            "skyvern_memory_search",
            "skyvern_record_output",
        ],
    }


def skyvern_memory_add(text: str, namespace: str = "skyvern") -> str:
    """Add memory using Skyvern format, but stored in OKTIMAS memory layer."""
    full_text = f"[skyvern] {text}"
    return ml.mem_add(full_text, ns=namespace)


def skyvern_memory_search(query: str, namespace: str = "skyvern", k: int = 3) -> list:
    """Search memory using Skyvern query format, using OKTIMAS memory layer."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def skyvern_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall (empire kernel compatible)."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[skyvern] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)