"""Outlines integration for OKtimas — Structured Generation.

Provides OKtimas-native access to Outlines's structured generation.
"""
from __future__ import annotations

import os
import warnings

_OUTLINES_AVAILABLE = False
try:
    import outlines
    _OUTLINES_AVAILABLE = True
except Exception:
    _OUTLINES_AVAILABLE = False
    warnings.warn(
        "outlines not installed. "
        "Install with: pip install outlines"
    )

from brain import memory_layer as ml


def is_outlines_available() -> bool:
    """Check if outlines is available."""
    return _OUTLINES_AVAILABLE


def get_outlines_status() -> str:
    """Get status of outlines integration."""
    if _OUTLINES_AVAILABLE:
        return "🟡 Outlines available"
    return "⚪ Outlines not installed"


def outlines_memory_add(text: str, namespace: str = "outlines") -> str:
    """Add memory using Outlines format."""
    full_text = f"[outlines] {text}"
    return ml.mem_add(full_text, ns=namespace)


def outlines_memory_search(query: str, namespace: str = "outlines", k: int = 3) -> list:
    """Search memory using Outlines query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def outlines_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[outlines] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
