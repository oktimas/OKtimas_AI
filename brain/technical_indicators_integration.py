"""Technical Indicators integration for OKtimas — TA-Lib support.

Provides OKtimas-native access to TA-Lib's technical analysis functions.
"""
from __future__ import annotations

import os
import warnings

_TECHNICAL_INDICATORS_AVAILABLE = False
try:
    import talib
    _TECHNICAL_INDICATORS_AVAILABLE = True
except Exception:
    _TECHNICAL_INDICATORS_AVAILABLE = False
    warnings.warn(
        "TA-Lib not installed. "
        "Install with: pip install TA-Lib"
    )

from brain import memory_layer as ml


def is_technical_indicators_available() -> bool:
    """Check if technical indicators (TA-Lib) is available."""
    return _TECHNICAL_INDICATORS_AVAILABLE


def get_technical_indicators_status() -> str:
    """Get status of technical indicators integration."""
    if _TECHNICAL_INDICATORS_AVAILABLE:
        return "🟡 Technical Indicators available"
    return "⚪ Technical Indicators not installed"


def is_talib_available() -> bool:
    """TA-Lib availability alias used by the registry."""
    return _TECHNICAL_INDICATORS_AVAILABLE


def get_talib_status() -> str:
    """TA-Lib status alias used by the registry."""
    return get_technical_indicators_status()


def technical_indicators_get_info() -> dict:
    """Discovery metadata for technical indicators."""
    return {
        "name": "Technical Indicators",
        "repo": "https://github.com/mrjbq7/ta-lib",
        "license": "BSD-2-Clause adapter; TA-Lib separate",
        "available": _TECHNICAL_INDICATORS_AVAILABLE,
        "capabilities": [
            "is_technical_indicators_available",
            "technical_indicators_memory_add",
            "technical_indicators_memory_search",
            "technical_indicators_record_output",
        ],
    }


def talib_get_info() -> dict:
    """TA-Lib discovery metadata alias used by the registry."""
    return technical_indicators_get_info()


def technical_indicators_memory_add(text: str, namespace: str = "technical_indicators") -> str:
    """Add memory using Technical Indicators format."""
    full_text = f"[technical_indicators] {text}"
    return ml.mem_add(full_text, ns=namespace)


def technical_indicators_memory_search(query: str, namespace: str = "technical_indicators", k: int = 3) -> list:
    """Search memory using Technical Indicators query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def talib_memory_add(text: str, namespace: str = "talib") -> str:
    """TA-Lib memory alias stored in OKTIMAS memory."""
    return technical_indicators_memory_add(text, namespace=namespace)


def talib_memory_search(query: str, namespace: str = "talib", k: int = 3) -> list:
    """TA-Lib memory search alias."""
    return technical_indicators_memory_search(query, namespace=namespace, k=k)


def technical_indicators_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[technical_indicators] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)


def talib_record_output(agent_label: str, task: str, output: str) -> None:
    """TA-Lib output alias."""
    technical_indicators_record_output(agent_label, task, output)