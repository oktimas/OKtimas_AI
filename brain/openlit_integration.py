"""OpenLIT integration for OKtimas — Observability.

Provides OKtimas-native access to OpenLIT's observability.
"""
from __future__ import annotations

import os
import warnings

_OPENLIT_AVAILABLE = False
try:
    import openlit
    _OPENLIT_AVAILABLE = True
except Exception:  # optional dep: ImportError + runtime loader errors:
    _OPENLIT_AVAILABLE = False
    warnings.warn(
        "openlit not installed." " Install with: pip install openlit"
    )

from brain import memory_layer as ml


def is_openlit_available() -> bool:
    """Check if openlit is available."""
    return _OPENLIT_AVAILABLE


def get_openlit_status() -> str:
    """Get status of openlit integration."""
    if _OPENLIT_AVAILABLE:
        return "🟡 OpenLIT available"
    return "⚪ OpenLIT not installed"


def openlit_memory_add(text: str, namespace: str = "openlit") -> str:
    """Add memory using OpenLIT format."""
    full_text = f"[openlit] {text}"
    return ml.mem_add(full_text, ns=namespace)


def openlit_memory_search(query: str, namespace: str = "openlit", k: int = 3) -> list:
    """Search memory using OpenLIT query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def openlit_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[openlit] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
