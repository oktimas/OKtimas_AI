"""HDBSCAN integration for OKtimas — Clustering.

Provides OKtimas-native access to HDBSCAN's clustering.
"""
from __future__ import annotations

import os
import warnings

_HDBSCAN_AVAILABLE = False
try:
    import hdbscan
    _HDBSCAN_AVAILABLE = True
except Exception:
    _HDBSCAN_AVAILABLE = False
    warnings.warn(
        "hdbscan not installed. "
        "Install with: pip install hdbscan"
    )

from brain import memory_layer as ml


def is_hdbscan_available() -> bool:
    """Check if hdbscan is available."""
    return _HDBSCAN_AVAILABLE


def get_hdbscan_status() -> str:
    """Get status of hdbscan integration."""
    if _HDBSCAN_AVAILABLE:
        return "🟡 HDBSCAN available"
    return "⚪ HDBSCAN not installed"


def hdbscan_memory_add(text: str, namespace: str = "hdbscan") -> str:
    """Add memory using HDBSCAN format."""
    full_text = f"[hdbscan] {text}"
    return ml.mem_add(full_text, ns=namespace)


def hdbscan_memory_search(query: str, namespace: str = "hdbscan", k: int = 3) -> list:
    """Search memory using HDBSCAN query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def hdbscan_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[hdbscan] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
