"""Coqui TTS integration for OKtimas — Text-to-Speech.

Provides OKtimas-native access to Coqui TTS.
"""
from __future__ import annotations

import os
import warnings

_COQUI_TTS_AVAILABLE = False
try:
    import TTS
    _COQUI_TTS_AVAILABLE = True
except Exception:
    _COQUI_TTS_AVAILABLE = False
    warnings.warn(
        "coqui-tts not installed. "
        "Install with: pip install TTS"
    )

from brain import memory_layer as ml


def is_coqui_tts_available() -> bool:
    """Check if coqui-tts is available."""
    return _COQUI_TTS_AVAILABLE


def get_coqui_tts_status() -> str:
    """Get status of coqui-tts integration."""
    if _COQUI_TTS_AVAILABLE:
        return "🟡 Coqui TTS available"
    return "⚪ Coqui TTS not installed"


def coqui_tts_memory_add(text: str, namespace: str = "coqui_tts") -> str:
    """Add memory using Coqui TTS format."""
    full_text = f"[coqui_tts] {text}"
    return ml.mem_add(full_text, ns=namespace)


def coqui_tts_memory_search(query: str, namespace: str = "coqui_tts", k: int = 3) -> list:
    """Search memory using Coqui TTS query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def coqui_tts_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[coqui_tts] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
