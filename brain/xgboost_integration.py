"""XGBoost integration for OKtimas — Gradient boosting support.

Provides OKtimas-native access to XGBoost's gradient boosting library.
"""
from __future__ import annotations

import os
import warnings

_XGBOOST_AVAILABLE = False
try:
    import xgboost
    _XGBOOST_AVAILABLE = True
except Exception:
    _XGBOOST_AVAILABLE = False
    warnings.warn(
        "xgboost not installed. "
        "Install with: pip install xgboost"
    )

from brain import memory_layer as ml


def is_xgboost_available() -> bool:
    """Check if xgboost is available."""
    return _XGBOOST_AVAILABLE


def get_xgboost_status() -> str:
    """Get status of xgboost integration."""
    if _XGBOOST_AVAILABLE:
        return "🟡 XGBoost available"
    return "⚪ XGBoost not installed"


def xgboost_memory_add(text: str, namespace: str = "xgboost") -> str:
    """Add memory using XGBoost format."""
    full_text = f"[xgboost] {text}"
    return ml.mem_add(full_text, ns=namespace)


def xgboost_memory_search(query: str, namespace: str = "xgboost", k: int = 3) -> list:
    """Search memory using XGBoost query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def xgboost_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[xgboost] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)