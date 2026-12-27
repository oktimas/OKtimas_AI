"""GluonTS integration for OKtimas — Probabilistic time series support.

Provides OKtimas-native access to Amazon's GluonTS probabilistic time series library.
"""
from __future__ import annotations

import os
import warnings

_GLUONTS_AVAILABLE = False
try:
    from gluonts import Dataset
    _GLUONTS_AVAILABLE = True
except Exception:
    _GLUONTS_AVAILABLE = False
    warnings.warn(
        "gluonts not installed. "
        "Install with: pip install gluonts"
    )

from brain import memory_layer as ml


def is_gluonts_available() -> bool:
    """Check if gluonts is available."""
    return _GLUONTS_AVAILABLE


def get_gluonts_status() -> str:
    """Get status of gluonts integration."""
    if _GLUONTS_AVAILABLE:
        return "🟡 GluonTS available"
    return "⚪ GluonTS not installed"


def gluonts_memory_add(text: str, namespace: str = "gluonts") -> str:
    """Add memory using GluonTS format."""
    full_text = f"[gluonts] {text}"
    return ml.mem_add(full_text, ns=namespace)


def gluonts_memory_search(query: str, namespace: str = "gluonts", k: int = 3) -> list:
    """Search memory using GluonTS query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def gluonts_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[gluonts] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)