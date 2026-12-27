"""PyMC integration for OKtimas — Bayesian Statistics.

Provides OKtimas-native access to PyMC's Bayesian statistics.
"""
from __future__ import annotations

import os
import warnings

_PYMC_AVAILABLE = False
try:
    import pymc
    _PYMC_AVAILABLE = True
except Exception:  # optional dep: ImportError + runtime loader errors:
    _PYMC_AVAILABLE = False
    warnings.warn(
        "pymc not installed. "
        "Install with: pip install pymc"
    )

from brain import memory_layer as ml


def is_pymc_available() -> bool:
    """Check if pymc is available."""
    return _PYMC_AVAILABLE


def get_pymc_status() -> str:
    """Get status of pymc integration."""
    if _PYMC_AVAILABLE:
        return "🟡 PyMC available"
    return "⚪ PyMC not installed"


def pymc_memory_add(text: str, namespace: str = "pymc") -> str:
    """Add memory using PyMC format."""
    full_text = f"[pymc] {text}"
    return ml.mem_add(full_text, ns=namespace)


def pymc_memory_search(query: str, namespace: str = "pymc", k: int = 3) -> list:
    """Search memory using PyMC query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def pymc_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[pymc] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
