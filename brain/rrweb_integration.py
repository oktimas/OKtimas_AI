"""rrweb integration for OKtimas — Session Replay.

Provides OKtimas-native access to rrweb's session replay format.
"""
from __future__ import annotations

import os
import warnings

_RRWEB_AVAILABLE = False
try:
    import rrweb
    _RRWEB_AVAILABLE = True
except Exception:
    _RRWEB_AVAILABLE = False
    warnings.warn(
        "rrweb not installed. "
        "Install with: pip install rrweb"
    )

from brain import memory_layer as ml


def is_rrweb_available() -> bool:
    """Check if rrweb is available."""
    return _RRWEB_AVAILABLE


def get_rrweb_status() -> str:
    """Get status of rrweb integration."""
    if _RRWEB_AVAILABLE:
        return "🟡 rrweb available"
    return "⚪ rrweb not installed"


def rrweb_memory_add(text: str, namespace: str = "rrweb") -> str:
    """Add memory using rrweb format."""
    full_text = f"[rrweb] {text}"
    return ml.mem_add(full_text, ns=namespace)


def rrweb_memory_search(query: str, namespace: str = "rrweb", k: int = 3) -> list:
    """Search memory using rrweb query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def rrweb_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[rrweb] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
