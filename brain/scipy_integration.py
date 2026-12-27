"""SciPy integration for OKtimas — Scientific Computing.

Provides OKtimas-native access to SciPy's scientific computing library.
"""
from __future__ import annotations

import os
import warnings

_SCIPY_AVAILABLE = False
try:
    import scipy
    _SCIPY_AVAILABLE = True
except Exception:  # optional dep: ImportError + runtime loader errors:
    _SCIPY_AVAILABLE = False
    warnings.warn(
        "scipy not installed. "
        "Install with: pip install scipy"
    )

from brain import memory_layer as ml


def is_scipy_available() -> bool:
    """Check if scipy is available."""
    return _SCIPY_AVAILABLE


def get_scipy_status() -> str:
    """Get status of scipy integration."""
    if _SCIPY_AVAILABLE:
        return "🟡 SciPy available"
    return "⚪ SciPy not installed"


def scipy_memory_add(text: str, namespace: str = "scipy") -> str:
    """Add memory using SciPy format."""
    full_text = f"[scipy] {text}"
    return ml.mem_add(full_text, ns=namespace)


def scipy_memory_search(query: str, namespace: str = "scipy", k: int = 3) -> list:
    """Search memory using SciPy query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def scipy_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[scipy] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
