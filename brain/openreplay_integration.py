"""OpenReplay integration for OKtimas — Session Replay.

Provides OKtimas-native access to OpenReplay's session replay.
"""
from __future__ import annotations

import os
import warnings

_OPENREPLAY_AVAILABLE = False
try:
    import openreplay
    _OPENREPLAY_AVAILABLE = True
except Exception:
    _OPENREPLAY_AVAILABLE = False
    warnings.warn(
        "openreplay not installed. "
        "Install with: pip install openreplay"
    )

from brain import memory_layer as ml


def is_openreplay_available() -> bool:
    """Check if openreplay is available."""
    return _OPENREPLAY_AVAILABLE


def get_openreplay_status() -> str:
    """Get status of openreplay integration."""
    if _OPENREPLAY_AVAILABLE:
        return "🟡 OpenReplay available"
    return "⚪ OpenReplay not installed"


def openreplay_memory_add(text: str, namespace: str = "openreplay") -> str:
    """Add memory using OpenReplay format."""
    full_text = f"[openreplay] {text}"
    return ml.mem_add(full_text, ns=namespace)


def openreplay_memory_search(query: str, namespace: str = "openreplay", k: int = 3) -> list:
    """Search memory using OpenReplay query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def openreplay_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[openreplay] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
