"""pandapower integration for OKtimas — Power systems simulation support.

Provides OKtimas-native access to pandapower's power systems analysis library.
"""
from __future__ import annotations

import os
import warnings

_PANDAPOWER_AVAILABLE = False
try:
    import pandapower
    _PANDAPOWER_AVAILABLE = True
except Exception:
    _PANDAPOWER_AVAILABLE = False
    warnings.warn(
        "pandapower not installed. "
        "Install with: pip install pandapower"
    )

from brain import memory_layer as ml


def is_pandapower_available() -> bool:
    """Check if pandapower is available."""
    return _PANDAPOWER_AVAILABLE


def get_pandapower_status() -> str:
    """Get status of pandapower integration."""
    if _PANDAPOWER_AVAILABLE:
        return "🟡 pandapower available"
    return "⚪ pandapower not installed"


def pandapower_memory_add(text: str, namespace: str = "pandapower") -> str:
    """Add memory using pandapower format."""
    full_text = f"[pandapower] {text}"
    return ml.mem_add(full_text, ns=namespace)


def pandapower_memory_search(query: str, namespace: str = "pandapower", k: int = 3) -> list:
    """Search memory using pandapower query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def pandapower_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[pandapower] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)