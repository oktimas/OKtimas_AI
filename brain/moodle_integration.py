"""Moodle integration for OKtimas — Learning Platform.

Provides OKtimas-native access to Moodle's learning platform.
"""
from __future__ import annotations

import os
import warnings

_MOODLE_AVAILABLE = False
try:
    import moodle
    _MOODLE_AVAILABLE = True
except Exception:
    _MOODLE_AVAILABLE = False
    warnings.warn(
        "moodle not installed. "
        "Install with: pip install moodle"
    )

from brain import memory_layer as ml


def is_moodle_available() -> bool:
    """Check if moodle is available."""
    return _MOODLE_AVAILABLE


def get_moodle_status() -> str:
    """Get status of moodle integration."""
    if _MOODLE_AVAILABLE:
        return "🟡 Moodle available"
    return "⚪ Moodle not installed"


def moodle_memory_add(text: str, namespace: str = "moodle") -> str:
    """Add memory using Moodle format."""
    full_text = f"[moodle] {text}"
    return ml.mem_add(full_text, ns=namespace)


def moodle_memory_search(query: str, namespace: str = "moodle", k: int = 3) -> list:
    """Search memory using Moodle query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def moodle_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[moodle] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
