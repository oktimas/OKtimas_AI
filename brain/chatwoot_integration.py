"""Chatwoot integration for OKtimas — Customer Support.

Provides OKtimas-native access to Chatwoot's customer support.
"""
from __future__ import annotations

import os
import warnings

_CHATWOOT_AVAILABLE = False
try:
    import chatwoot
    _CHATWOOT_AVAILABLE = True
except Exception:
    _CHATWOOT_AVAILABLE = False
    warnings.warn(
        "chatwoot not installed. "
        "Install with: pip install chatwoot"
    )

from brain import memory_layer as ml


def is_chatwoot_available() -> bool:
    """Check if chatwoot is available."""
    return _CHATWOOT_AVAILABLE


def get_chatwoot_status() -> str:
    """Get status of chatwoot integration."""
    if _CHATWOOT_AVAILABLE:
        return "🟡 Chatwoot available"
    return "⚪ Chatwoot not installed"


def chatwoot_memory_add(text: str, namespace: str = "chatwoot") -> str:
    """Add memory using Chatwoot format."""
    full_text = f"[chatwoot] {text}"
    return ml.mem_add(full_text, ns=namespace)


def chatwoot_memory_search(query: str, namespace: str = "chatwoot", k: int = 3) -> list:
    """Search memory using Chatwoot query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def chatwoot_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[chatwoot] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
