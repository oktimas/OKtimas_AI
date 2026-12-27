"""Matplotlib integration for OKtimas — Plotting.

Provides OKtimas-native access to Matplotlib's plotting.
"""
from __future__ import annotations

import os
import warnings

from brain.lazy_optional import OptionalModule

# Matplotlib costs ~2.4s at import (measured with -X importtime), so it is probed
# on first use instead of making every agent boot pay for it.
_MATPLOTLIB = OptionalModule("matplotlib")

from brain import memory_layer as ml


def is_matplotlib_available() -> bool:
    """Check if matplotlib is available."""
    return _MATPLOTLIB.available()


def get_matplotlib_status() -> str:
    """Get status of matplotlib integration."""
    if _MATPLOTLIB.available():
        return "🟡 Matplotlib available"
    return "⚪ Matplotlib not installed"


def matplotlib_memory_add(text: str, namespace: str = "matplotlib") -> str:
    """Add memory using Matplotlib format."""
    full_text = f"[matplotlib] {text}"
    return ml.mem_add(full_text, ns=namespace)


def matplotlib_memory_search(query: str, namespace: str = "matplotlib", k: int = 3) -> list:
    """Search memory using Matplotlib query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def matplotlib_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[matplotlib] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
