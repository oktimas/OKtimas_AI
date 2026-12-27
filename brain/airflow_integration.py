"""Apache Airflow integration for OKtimas — Workflow Orchestration.

Provides OKtimas-native access to Apache Airflow's workflow orchestration.
"""
from __future__ import annotations

import os
import warnings

_AIRFLOW_AVAILABLE = False
try:
    import airflow
    _AIRFLOW_AVAILABLE = True
except Exception:
    _AIRFLOW_AVAILABLE = False
    warnings.warn(
        "apache airflow not installed. "
        "Install with: pip install apache-airflow"
    )

from brain import memory_layer as ml


def is_airflow_available() -> bool:
    """Check if apache airflow is available."""
    return _AIRFLOW_AVAILABLE


def get_airflow_status() -> str:
    """Get status of airflow integration."""
    if _AIRFLOW_AVAILABLE:
        return "🟡 Apache Airflow available"
    return "⚪ Apache Airflow not installed"


def airflow_memory_add(text: str, namespace: str = "airflow") -> str:
    """Add memory using Airflow format."""
    full_text = f"[airflow] {text}"
    return ml.mem_add(full_text, ns=namespace)


def airflow_memory_search(query: str, namespace: str = "airflow", k: int = 3) -> list:
    """Search memory using Airflow query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def airflow_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[airflow] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
