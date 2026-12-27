"""Nixtla NeuralForecast integration for OKtimas — Neural forecasting support.

Provides OKtimas-native access to Nixtla's NeuralForecast library.
"""
from __future__ import annotations

import os
import warnings

_NIXTLA_NEURALFORECAST_AVAILABLE = False
try:
    from neuralforecast import NeuralForecast
    _NIXTLA_NEURALFORECAST_AVAILABLE = True
except Exception:
    _NIXTLA_NEURALFORECAST_AVAILABLE = False
    warnings.warn(
        "neuralforecast not installed. "
        "Install with: pip install neuralforecast"
    )

from brain import memory_layer as ml


def is_nixtla_neuralforecast_available() -> bool:
    """Check if nixtla neuralforecast is available."""
    return _NIXTLA_NEURALFORECAST_AVAILABLE


def get_nixtla_neuralforecast_status() -> str:
    """Get status of nixtla neuralforecast integration."""
    if _NIXTLA_NEURALFORECAST_AVAILABLE:
        return "🟡 Nixtla NeuralForecast available"
    return "⚪ Nixtla NeuralForecast not installed"


def nixtla_neuralforecast_memory_add(text: str, namespace: str = "nixtla_neuralforecast") -> str:
    """Add memory using Nixtla NeuralForecast format."""
    full_text = f"[nixtla_neuralforecast] {text}"
    return ml.mem_add(full_text, ns=namespace)


def nixtla_neuralforecast_memory_search(query: str, namespace: str = "nixtla_neuralforecast", k: int = 3) -> list:
    """Search memory using Nixtla NeuralForecast query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def nixtla_neuralforecast_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[nixtla_neuralforecast] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)