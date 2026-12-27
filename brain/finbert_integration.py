"""FinBERT integration for OKtimas — Financial BERT support.

Provides OKtimas-native access to FinBERT's financial sentiment model.
"""
from __future__ import annotations

import os
import warnings

_FINBERT_AVAILABLE = False
try:
    from finbert import FinBERT
    _FINBERT_AVAILABLE = True
except Exception:
    _FINBERT_AVAILABLE = False
    warnings.warn(
        "finbert not installed. "
        "Install with: pip install finbert"
    )

from brain import memory_layer as ml


def is_finbert_available() -> bool:
    """Check if finbert is available."""
    return _FINBERT_AVAILABLE


def get_finbert_status() -> str:
    """Get status of finbert integration."""
    if _FINBERT_AVAILABLE:
        return "🟡 FinBERT available"
    return "⚪ FinBERT not installed"


def finbert_memory_add(text: str, namespace: str = "finbert") -> str:
    """Add memory using FinBERT format."""
    full_text = f"[finbert] {text}"
    return ml.mem_add(full_text, ns=namespace)


def finbert_memory_search(query: str, namespace: str = "finbert", k: int = 3) -> list:
    """Search memory using FinBERT query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def finbert_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[finbert] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)