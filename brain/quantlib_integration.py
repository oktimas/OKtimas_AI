"""QuantLib integration for OKtimas — QuantLib.

Provides OKtimas-native access to QuantLib's financial engineering library.
"""
from __future__ import annotations

import os
import warnings

_QUANTLIB_AVAILABLE = False
try:
    import QuantLib
    _QUANTLIB_AVAILABLE = True
except Exception:  # optional dep: ImportError + runtime loader errors:
    _QUANTLIB_AVAILABLE = False
    warnings.warn(
        "quantlib not installed. "
        "Install with: pip install QuantLib"
    )

from brain import memory_layer as ml


def is_quantlib_available() -> bool:
    """Check if quantlib is available."""
    return _QUANTLIB_AVAILABLE


def get_quantlib_status() -> str:
    """Get status of quantlib integration."""
    if _QUANTLIB_AVAILABLE:
        return "🟡 QuantLib available"
    return "⚪ QuantLib not installed"


def quantlib_memory_add(text: str, namespace: str = "quantlib") -> str:
    """Add memory using QuantLib format."""
    full_text = f"[quantlib] {text}"
    return ml.mem_add(full_text, ns=namespace)


def quantlib_memory_search(query: str, namespace: str = "quantlib", k: int = 3) -> list:
    """Search memory using QuantLib query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def quantlib_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[quantlib] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
