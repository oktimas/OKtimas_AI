"""Instructor integration for OKtimas — Structured Output.

Provides OKtimas-native access to Instructor's structured output.
"""
from __future__ import annotations

import os
import warnings

_INSTRUCTOR_AVAILABLE = False
try:
    import instructor
    _INSTRUCTOR_AVAILABLE = True
except Exception:
    _INSTRUCTOR_AVAILABLE = False
    warnings.warn(
        "instructor not installed. "
        "Install with: pip install instructor"
    )

from brain import memory_layer as ml


def is_instructor_available() -> bool:
    """Check if instructor is available."""
    return _INSTRUCTOR_AVAILABLE


def get_instructor_status() -> str:
    """Get status of instructor integration."""
    if _INSTRUCTOR_AVAILABLE:
        return "🟡 Instructor available"
    return "⚪ Instructor not installed"


def instructor_memory_add(text: str, namespace: str = "instructor") -> str:
    """Add memory using Instructor format."""
    full_text = f"[instructor] {text}"
    return ml.mem_add(full_text, ns=namespace)


def instructor_memory_search(query: str, namespace: str = "instructor", k: int = 3) -> list:
    """Search memory using Instructor query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def instructor_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[instructor] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)


def instructor_get_info() -> dict:
    """Return Instructor integration info."""
    return {
        "name": "Instructor",
        "repo": "https://github.com/567-labs/instructor",
        "license": "MIT",
        "available": _INSTRUCTOR_AVAILABLE,
        "capabilities": [
            "is_instructor_available",
            "instructor_memory_add",
            "instructor_memory_search",
            "instructor_record_output",
        ],
    }
