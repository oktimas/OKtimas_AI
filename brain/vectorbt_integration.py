"""Vectorbt integration for OKtimas — Vector backtesting support.

Provides OKtimas-native access to Vectorbt's vectorized backtesting library.
"""
from __future__ import annotations

import os
import warnings

_VECTORBT_AVAILABLE = False
try:
    import vectorbt
    _VECTORBT_AVAILABLE = True
except Exception:
    _VECTORBT_AVAILABLE = False
    warnings.warn(
        "vectorbt not installed. "
        "Install with: pip install vectorbt"
    )

from brain import memory_layer as ml


def is_vectorbt_available() -> bool:
    """Check if vectorbt is available."""
    return _VECTORBT_AVAILABLE


def get_vectorbt_status() -> str:
    """Get status of vectorbt integration."""
    if _VECTORBT_AVAILABLE:
        return "🟡 Vectorbt available"
    return "⚪ Vectorbt not installed"


def vectorbt_memory_add(text: str, namespace: str = "vectorbt") -> str:
    """Add memory using Vectorbt format."""
    full_text = f"[vectorbt] {text}"
    return ml.mem_add(full_text, ns=namespace)


def vectorbt_memory_search(query: str, namespace: str = "vectorbt", k: int = 3) -> list:
    """Search memory using Vectorbt query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def vectorbt_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[vectorbt] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)