"""MLflow integration for OKtimas — MLOps support.

Provides OKtimas-native access to MLflow's machine learning operations platform.
"""
from __future__ import annotations

import os
import warnings

_MLFLOW_AVAILABLE = False
try:
    import mlflow
    _MLFLOW_AVAILABLE = True
except Exception:
    _MLFLOW_AVAILABLE = False
    warnings.warn(
        "mlflow not installed. "
        "Install with: pip install mlflow"
    )

from brain import memory_layer as ml


def is_mlflow_available() -> bool:
    """Check if mlflow is available."""
    return _MLFLOW_AVAILABLE


def get_mlflow_status() -> str:
    """Get status of mlflow integration."""
    if _MLFLOW_AVAILABLE:
        return "🟡 MLflow available"
    return "⚪ MLflow not installed"


def mlflow_memory_add(text: str, namespace: str = "mlflow") -> str:
    """Add memory using MLflow format."""
    full_text = f"[mlflow] {text}"
    return ml.mem_add(full_text, ns=namespace)


def mlflow_memory_search(query: str, namespace: str = "mlflow", k: int = 3) -> list:
    """Search memory using MLflow query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def mlflow_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[mlflow] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)