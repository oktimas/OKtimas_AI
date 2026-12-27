"""Anki integration for OKtimas — Flashcards.

Provides OKtimas-native access to Anki's flashcard system.
"""
from __future__ import annotations

import os
import warnings

_ANKI_AVAILABLE = False
try:
    import anki
    _ANKI_AVAILABLE = True
except Exception:
    _ANKI_AVAILABLE = False
    warnings.warn(
        "anki not installed. "
        "Install with: pip install anki"
    )

from brain import memory_layer as ml


def is_anki_available() -> bool:
    """Check if anki is available."""
    return _ANKI_AVAILABLE


def get_anki_status() -> str:
    """Get status of anki integration."""
    if _ANKI_AVAILABLE:
        return "🟡 Anki available"
    return "⚪ Anki not installed"


def anki_memory_add(text: str, namespace: str = "anki") -> str:
    """Add memory using Anki format."""
    full_text = f"[anki] {text}"
    return ml.mem_add(full_text, ns=namespace)


def anki_memory_search(query: str, namespace: str = "anki", k: int = 3) -> list:
    """Search memory using Anki query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def anki_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[anki] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
