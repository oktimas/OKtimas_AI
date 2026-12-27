"""FreeCodeCamp integration for OKtimas — Learning Platform.

Provides OKtimas-native access to FreeCodeCamp's learning platform.
"""
from __future__ import annotations

import os
import warnings

_FREECODERAMP_AVAILABLE = False
try:
    import freecodecamp
    _FREECODERAMP_AVAILABLE = True
except Exception:
    _FREECODERAMP_AVAILABLE = False
    warnings.warn(
        "freecodecamp not installed. "
        "Install with: pip install freecodecamp"
    )

from brain import memory_layer as ml


def is_freecodecamp_available() -> bool:
    """Check if freecodecamp is available."""
    return _FREECODERAMP_AVAILABLE


def get_freecodecamp_status() -> str:
    """Get status of freecodecamp integration."""
    if _FREECODERAMP_AVAILABLE:
        return "🟡 FreeCodeCamp available"
    return "⚪ FreeCodeCamp not installed"


def freecodecamp_memory_add(text: str, namespace: str = "freecodecamp") -> str:
    """Add memory using FreeCodeCamp format."""
    full_text = f"[freecodecamp] {text}"
    return ml.mem_add(full_text, ns=namespace)


def freecodecamp_memory_search(query: str, namespace: str = "freecodecamp", k: int = 3) -> list:
    """Search memory using FreeCodeCamp query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def freecodecamp_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[freecodecamp] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
