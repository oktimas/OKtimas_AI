"""NeuralForecast integration for OKtimas — Neural forecasting support.

Provides OKtimas-native access to NeuralForecast's neural network-based forecasting.
"""
from __future__ import annotations

import os
import warnings

_NEURALFORECAST_AVAILABLE = False
try:
    from neuralforecast import NeuralForecast
    _NEURALFORECAST_AVAILABLE = True
except Exception:
    _NEURALFORECAST_AVAILABLE = False
    warnings.warn(
        "neuralforecast not installed. "
        "Install with: pip install neuralforecast"
    )

from brain import memory_layer as ml


def is_neuralforecast_available() -> bool:
    """Check if neuralforecast is available."""
    return _NEURALFORECAST_AVAILABLE


def get_neuralforecast_status() -> str:
    """Get status of neuralforecast integration."""
    if _NEURALFORECAST_AVAILABLE:
        return "🟡 NeuralForecast available"
    return "⚪ NeuralForecast not installed"


def neuralforecast_memory_add(text: str, namespace: str = "neuralforecast") -> str:
    """Add memory using NeuralForecast format."""
    full_text = f"[neuralforecast] {text}"
    return ml.mem_add(full_text, ns=namespace)


def neuralforecast_memory_search(query: str, namespace: str = "neuralforecast", k: int = 3) -> list:
    """Search memory using NeuralForecast query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def neuralforecast_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[neuralforecast] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)