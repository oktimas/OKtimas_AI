"""CopilotKit integration for OKtimas — Coding.

Provides OKtimas-native access to CopilotKit's coding tools.
"""
from __future__ import annotations

import os
import warnings

_COPILOTKIT_AVAILABLE = False
try:
    import copilotkit
    _COPILOTKIT_AVAILABLE = True
except Exception:  # optional dep: ImportError + runtime loader errors:
    _COPILOTKIT_AVAILABLE = False
    warnings.warn(
        "copilotkit not installed. Install with: pip install copilotkit"
    )

from brain import memory_layer as ml

def is_copilotkit_available() -> bool:
    """Check if copilotkit is available."""
    return _COPILOTKIT_AVAILABLE

def get_copilotkit_status() -> str:
    """Get status of copilotkit integration."""
    if _COPILOTKIT_AVAILABLE:
        return "🟡 CopilotKit available"
    return "⚪ CopilotKit not installed"

def copilotkit_memory_add(text: str, namespace: str = "copilotkit") -> str:
    """Add memory using CopilotKit format."""
    full_text = f"[copilotkit] {text}"
    return ml.mem_add(full_text, ns=namespace)

def copilotkit_memory_search(query: str, namespace: str = "copilotkit", k: int = 3) -> list:
    """Search memory using CopilotKit query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows

def copilotkit_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[copilotkit] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
