"""Meltano integration for OKtimas — Data Pipelines.

Provides OKtimas-native access to Meltano's data pipelines.
"""
from __future__ import annotations

import os
import warnings

_MELTANO_AVAILABLE = False
try:
    import meltano
    _MELTANO_AVAILABLE = True
except Exception:  # optional dep: ImportError + runtime loader errors:
    _MELTANO_AVAILABLE = False
    warnings.warn(
        "meltano not installed. Install with: pip install meltano"
    )

from brain import memory_layer as ml


def is_meltano_available() -> bool:
    """Check if meltano is available."""
    return _MELTANO_AVAILABLE


def get_meltano_status() -> str:
    """Get status of meltano integration."""
    if _MELTANO_AVAILABLE:
        return "🟡 Meltano available"
    return "⚪ Meltano not installed"


def meltano_memory_add(text: str, namespace: str = "meltano") -> str:
    """Add memory using Meltano format."""
    full_text = f"[meltano] {text}"
    return ml.mem_add(full_text, ns=namespace)


def meltano_memory_search(query: str, namespace: str = "meltano", k: int = 3) -> list:
    """Search memory using Meltano query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def meltano_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[meltano] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
