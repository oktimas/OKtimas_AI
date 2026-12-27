"""sktime integration for OKtimas — Unified time series support.

Provides OKtimas-native access to sktime's unified time series framework.
"""
from __future__ import annotations

import os
import warnings

_SKTIME_AVAILABLE = False
try:
    import sktime
    _SKTIME_AVAILABLE = True
except Exception:
    _SKTIME_AVAILABLE = False
    warnings.warn(
        "sktime not installed. "
        "Install with: pip install sktime"
    )

from brain import memory_layer as ml


def is_sktime_available() -> bool:
    """Check if sktime is available."""
    return _SKTIME_AVAILABLE


def get_sktime_status() -> str:
    """Get status of sktime integration."""
    if _SKTIME_AVAILABLE:
        return "🟡 sktime available"
    return "⚪ sktime not installed"


def sktime_memory_add(text: str, namespace: str = "sktime") -> str:
    """Add memory using sktime format."""
    full_text = f"[sktime] {text}"
    return ml.mem_add(full_text, ns=namespace)


def sktime_memory_search(query: str, namespace: str = "sktime", k: int = 3) -> list:
    """Search memory using sktime query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def sktime_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[sktime] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)