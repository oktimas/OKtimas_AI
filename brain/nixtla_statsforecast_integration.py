"""Nixtla StatsForecast integration for OKtimas — Statistical forecasting support.

Provides OKtimas-native access to Nixtla's StatsForecast library.
"""
from __future__ import annotations

import os
import warnings

_NIXTLA_STATSFORECAST_AVAILABLE = False
try:
    from statsforecast import StatsForecast
    _NIXTLA_STATSFORECAST_AVAILABLE = True
except Exception:
    _NIXTLA_STATSFORECAST_AVAILABLE = False
    warnings.warn(
        "statsforecast not installed. "
        "Install with: pip install statsforecast"
    )

from brain import memory_layer as ml


def is_nixtla_statsforecast_available() -> bool:
    """Check if nixtla statsforecast is available."""
    return _NIXTLA_STATSFORECAST_AVAILABLE


def get_nixtla_statsforecast_status() -> str:
    """Get status of nixtla statsforecast integration."""
    if _NIXTLA_STATSFORECAST_AVAILABLE:
        return "🟡 Nixtla StatsForecast available"
    return "⚪ Nixtla StatsForecast not installed"


def nixtla_statsforecast_memory_add(text: str, namespace: str = "nixtla_statsforecast") -> str:
    """Add memory using Nixtla StatsForecast format."""
    full_text = f"[nixtla_statsforecast] {text}"
    return ml.mem_add(full_text, ns=namespace)


def nixtla_statsforecast_memory_search(query: str, namespace: str = "nixtla_statsforecast", k: int = 3) -> list:
    """Search memory using Nixtla StatsForecast query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def nixtla_statsforecast_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[nixtla_statsforecast] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)