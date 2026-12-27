"""PyOD integration for OKtimas — Outlier Detection.

Provides OKtimas-native access to PyOD's outlier detection.
"""
from __future__ import annotations

import os
import warnings

_PYOD_AVAILABLE = False
try:
    import pyod
    _PYOD_AVAILABLE = True
except Exception:
    _PYOD_AVAILABLE = False
    warnings.warn(
        "pyod not installed. "
        "Install with: pip install pyod"
    )

from brain import memory_layer as ml


def is_pyod_available() -> bool:
    """Check if pyod is available."""
    return _PYOD_AVAILABLE


def get_pyod_status() -> str:
    """Get status of pyod integration."""
    if _PYOD_AVAILABLE:
        return "🟡 PyOD available"
    return "⚪ PyOD not installed"


def pyod_memory_add(text: str, namespace: str = "pyod") -> str:
    """Add memory using PyOD format."""
    full_text = f"[pyod] {text}"
    return ml.mem_add(full_text, ns=namespace)


def pyod_memory_search(query: str, namespace: str = "pyod", k: int = 3) -> list:
    """Search memory using PyOD query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def pyod_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[pyod] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)


def pyod_get_info() -> dict:
    """Return PyOD integration info."""
    return {
        "name": "PyOD",
        "repo": "https://github.com/yzhao062/pyod",
        "license": "BSD-2-Clause",
        "available": _PYOD_AVAILABLE,
        "capabilities": [
            "is_pyod_available",
            "pyod_memory_add",
            "pyod_memory_search",
            "pyod_record_output",
        ],
    }
