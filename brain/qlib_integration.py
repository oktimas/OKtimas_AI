"""Qlib integration for OKtimas — Quantitative finance research platform.

Provides OKtimas-native access to Qlib's quantitative finance research framework.
"""
from __future__ import annotations

import os
import warnings

_QLIB_AVAILABLE = False
try:
    import qlib
    _QLIB_AVAILABLE = True
except Exception:
    _QLIB_AVAILABLE = False
    warnings.warn(
        "qlib not installed. "
        "Install with: pip install qlib"
    )

from brain import memory_layer as ml


def is_qlib_available() -> bool:
    """Check if qlib is available."""
    return _QLIB_AVAILABLE


def get_qlib_status() -> str:
    """Get status of qlib integration."""
    if _QLIB_AVAILABLE:
        return "🟡 Qlib available"
    return "⚪ Qlib not installed"


def qlib_memory_add(text: str, namespace: str = "qlib") -> str:
    """Add memory using Qlib format."""
    full_text = f"[qlib] {text}"
    return ml.mem_add(full_text, ns=namespace)


def qlib_memory_search(query: str, namespace: str = "qlib", k: int = 3) -> list:
    """Search memory using Qlib query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def qlib_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[qlib] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)