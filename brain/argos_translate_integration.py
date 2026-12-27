"""Argos Translate integration for OKtimas — Translation.

Provides OKtimas-native access to ArgTranslate's translation.
"""
from __future__ import annotations

import os
import warnings

_ARGOS_TRANSLATE_AVAILABLE = False
try:
    import argostranslate
    _ARGOS_TRANSLATE_AVAILABLE = True
except Exception:
    _ARGOS_TRANSLATE_AVAILABLE = False
    warnings.warn(
        "argos-translate not installed. "
        "Install with: pip install argos-translate"
    )

from brain import memory_layer as ml


def is_argos_translate_available() -> bool:
    """Check if argos-translate is available."""
    return _ARGOS_TRANSLATE_AVAILABLE


def get_argos_translate_status() -> str:
    """Get status of argos-translate integration."""
    if _ARGOS_TRANSLATE_AVAILABLE:
        return "🟡 argos-translate available"
    return "⚪ argos-translate not installed"


def argos_translate_memory_add(text: str, namespace: str = "argos_translate") -> str:
    """Add memory using argos-translate format."""
    full_text = f"[argos_translate] {text}"
    return ml.mem_add(full_text, ns=namespace)


def argos_translate_memory_search(query: str, namespace: str = "argos_translate", k: int = 3) -> list:
    """Search memory using argos-translate query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def argos_translate_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[argos_translate] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
