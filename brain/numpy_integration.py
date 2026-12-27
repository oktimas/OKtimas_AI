"""NumPy integration for OKtimas — Numerical Computing.

Provides OKtimas-native access to NumPy's numerical computing library.
"""
from __future__ import annotations

import os
import warnings

_NUMPY_AVAILABLE = False
try:
    import numpy
    _NUMPY_AVAILABLE = True
except Exception:  # optional dep: ImportError + runtime loader errors:
    _NUMPY_AVAILABLE = False
    warnings.warn(
        "numpy not installed. "
        "Install with: pip install numpy"
    )

from brain import memory_layer as ml


def is_numpy_available() -> bool:
    """Check if numpy is available."""
    return _NUMPY_AVAILABLE


def get_numpy_status() -> str:
    """Get status of numpy integration."""
    if _NUMPY_AVAILABLE:
        return "🟡 NumPy available"
    return "⚪ NumPy not installed"


def numpy_memory_add(text: str, namespace: str = "numpy") -> str:
    """Add memory using NumPy format."""
    full_text = f"[numpy] {text}"
    return ml.mem_add(full_text, ns=namespace)


def numpy_memory_search(query: str, namespace: str = "numpy", k: int = 3) -> list:
    """Search memory using NumPy query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def numpy_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[numpy] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
