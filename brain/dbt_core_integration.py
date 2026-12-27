"""dbt-core integration for OKtimas — Data Transformation.

Provides OKtimas-native access to dbt-core's data transformation framework.
"""
from __future__ import annotations

import os
import warnings

_DBT_CORE_AVAILABLE = False
try:
    import dbt_core
    _DBT_CORE_AVAILABLE = True
except Exception:
    _DBT_CORE_AVAILABLE = False
    warnings.warn(
        "dbt-core not installed. "
        "Install with: pip install dbt-core"
    )

from brain import memory_layer as ml


def is_dbt_core_available() -> bool:
    """Check if dbt-core is available."""
    return _DBT_CORE_AVAILABLE


def get_dbt_core_status() -> str:
    """Get status of dbt-core integration."""
    if _DBT_CORE_AVAILABLE:
        return "🟡 dbt-core available"
    return "⚪ dbt-core not installed"


def dbt_core_memory_add(text: str, namespace: str = "dbt_core") -> str:
    """Add memory using dbt-core format."""
    full_text = f"[dbt_core] {text}"
    return ml.mem_add(full_text, ns=namespace)


def dbt_core_memory_search(query: str, namespace: str = "dbt_core", k: int = 3) -> list:
    """Search memory using dbt-core query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def dbt_core_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[dbt_core] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
