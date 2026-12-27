"""Airbyte integration for OKtimas — Data Integration.

Provides OKtimas-native access to Airbyte's data integration platform.
"""
from __future__ import annotations

import os
import warnings

_AIRBYTE_AVAILABLE = False
try:
    import airbyte
    _AIRBYTE_AVAILABLE = True
except Exception:  # optional dep: ImportError + runtime loader errors:
    _AIRBYTE_AVAILABLE = False
    warnings.warn(
        "airbyte not installed. Install with: pip install airbyte"
    )

from brain import memory_layer as ml


def is_airbyte_available() -> bool:
    """Check if airbyte is available."""
    return _AIRBYTE_AVAILABLE


def get_airbyte_status() -> str:
    """Get status of airbyte integration."""
    if _AIRBYTE_AVAILABLE:
        return "🟡 Airbyte available"
    return "⚪ Airbyte not installed"


def airbyte_memory_add(text: str, namespace: str = "airbyte") -> str:
    """Add memory using Airbyte format."""
    full_text = f"[airbyte] {text}"
    return ml.mem_add(full_text, ns=namespace)


def airbyte_memory_search(query: str, namespace: str = "airbyte", k: int = 3) -> list:
    """Search memory using Airbyte query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def airbyte_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[airbyte] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
