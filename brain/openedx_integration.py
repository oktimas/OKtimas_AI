"""Open edX integration for OKtimas — Learning Platform.

Provides OKtimas-native access to Open edX's learning platform.
"""
from __future__ import annotations

import os
import warnings

_OPENEDX_AVAILABLE = False
try:
    import openedx
    _OPENEDX_AVAILABLE = True
except Exception:
    _OPENEDX_AVAILABLE = False
    warnings.warn(
        "openedx not installed. "
        "Install with: pip install openedx"
    )

from brain import memory_layer as ml


def is_openedx_available() -> bool:
    """Check if openedx is available."""
    return _OPENEDX_AVAILABLE


def get_openedx_status() -> str:
    """Get status of openedx integration."""
    if _OPENEDX_AVAILABLE:
        return "🟡 Open edX available"
    return "⚪ Open edX not installed"


def openedx_memory_add(text: str, namespace: str = "openedx") -> str:
    """Add memory using Open edX format."""
    full_text = f"[openedx] {text}"
    return ml.mem_add(full_text, ns=namespace)


def openedx_memory_search(query: str, namespace: str = "openedx", k: int = 3) -> list:
    """Search memory using Open edX query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def openedx_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[openedx] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
