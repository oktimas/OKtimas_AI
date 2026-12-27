"""SCIP integration for OKtimas — SCIP Optimization.

Provides OKtimas-native access to SCIP optimization.
"""
from __future__ import annotations

import os
import warnings

_SCIP_AVAILABLE = False
try:
    import scip
    _SCIP_AVAILABLE = True
except Exception:
    _SCIP_AVAILABLE = False
    warnings.warn(
        "SCIP not installed. "
        "Install with: pip install scip"
    )

from brain import memory_layer as ml


def is_scip_available() -> bool:
    """Check if SCIP is available."""
    return _SCIP_AVAILABLE


def get_scip_status() -> str:
    """Get status of SCIP integration."""
    if _SCIP_AVAILABLE:
        return "🟡 SCIP available"
    return "⚪ SCIP not installed"


def scip_memory_add(text: str, namespace: str = "scip") -> str:
    """Add memory using SCIP format."""
    full_text = f"[scip] {text}"
    return ml.mem_add(full_text, ns=namespace)


def scip_memory_search(query: str, namespace: str = "scip", k: int = 3) -> list:
    """Search memory using SCIP query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def scip_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[scip] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)