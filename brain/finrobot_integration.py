"""FinRobot integration for OKtimas — AI-powered finance analysis support.

Provides OKtimas-native access to FinRobot's AI finance framework.
"""
from __future__ import annotations

import os
import warnings

_FINROBOT_AVAILABLE = False
try:
    import finrobot
    _FINROBOT_AVAILABLE = True
except Exception:
    _FINROBOT_AVAILABLE = False
    warnings.warn(
        "finrobot not installed. "
        "Install with: pip install finrobot"
    )

from brain import memory_layer as ml


def is_finrobot_available() -> bool:
    """Check if finrobot is available."""
    return _FINROBOT_AVAILABLE


def get_finrobot_status() -> str:
    """Get status of finrobot integration."""
    if _FINROBOT_AVAILABLE:
        return "🟡 FinRobot available"
    return "⚪ FinRobot not installed"


def finrobot_memory_add(text: str, namespace: str = "finrobot") -> str:
    """Add memory using FinRobot format."""
    full_text = f"[finrobot] {text}"
    return ml.mem_add(full_text, ns=namespace)


def finrobot_memory_search(query: str, namespace: str = "finrobot", k: int = 3) -> list:
    """Search memory using FinRobot query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def finrobot_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[finrobot] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)