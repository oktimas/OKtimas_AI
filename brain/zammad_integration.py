"""Zammad integration for OKtimas — Customer Support.

Provides OKtimas-native access to Zammad's customer support.
"""
from __future__ import annotations

import os
import warnings

_ZAMMAD_AVAILABLE = False
try:
    import zammad
    _ZAMMAD_AVAILABLE = True
except Exception:
    _ZAMMAD_AVAILABLE = False
    warnings.warn(
        "zammad not installed. "
        "Install with: pip install zammad"
    )

from brain import memory_layer as ml


def is_zammad_available() -> bool:
    """Check if zammad is available."""
    return _ZAMMAD_AVAILABLE


def get_zammad_status() -> str:
    """Get status of zammad integration."""
    if _ZAMMAD_AVAILABLE:
        return "🟡 Zammad available"
    return "⚪ Zammad not installed"


def zammad_memory_add(text: str, namespace: str = "zammad") -> str:
    """Add memory using Zammad format."""
    full_text = f"[zammad] {text}"
    return ml.mem_add(full_text, ns=namespace)


def zammad_memory_search(query: str, namespace: str = "zammad", k: int = 3) -> list:
    """Search memory using Zammad query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def zammad_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[zammad] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
