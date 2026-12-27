"""PyTorch Forecasting integration for OKtimas — PyTorch-based forecasting support.

Provides OKtimas-native access to PyTorch Forecasting library.
"""
from __future__ import annotations

import os
import warnings

_PYTORCH_FORECASTING_AVAILABLE = False
try:
    import pytorch_forecasting
    _PYTORCH_FORECASTING_AVAILABLE = True
except Exception:
    _PYTORCH_FORECASTING_AVAILABLE = False
    warnings.warn(
        "pytorch-forecasting not installed. "
        "Install with: pip install pytorch-forecasting"
    )

from brain import memory_layer as ml


def is_pytorch_forecasting_available() -> bool:
    """Check if pytorch-forecasting is available."""
    return _PYTORCH_FORECASTING_AVAILABLE


def get_pytorch_forecasting_status() -> str:
    """Get status of pytorch-forecasting integration."""
    if _PYTORCH_FORECASTING_AVAILABLE:
        return "🟡 PyTorch Forecasting available"
    return "⚪ PyTorch Forecasting not installed"


def pytorch_forecasting_memory_add(text: str, namespace: str = "pytorch_forecasting") -> str:
    """Add memory using PyTorch Forecasting format."""
    full_text = f"[pytorch_forecasting] {text}"
    return ml.mem_add(full_text, ns=namespace)


def pytorch_forecasting_memory_search(query: str, namespace: str = "pytorch_forecasting", k: int = 3) -> list:
    """Search memory using PyTorch Forecasting query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def pytorch_forecasting_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[pytorch_forecasting] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)