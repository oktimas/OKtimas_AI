"""Gradio integration for OKtimas — ML Web Interfaces.

Provides OKtimas-native access to Gradio's ML interfaces.
"""
from __future__ import annotations

import os
import warnings

_GRADIO_AVAILABLE = False
try:
    import gradio
    _GRADIO_AVAILABLE = True
except Exception:
    _GRADIO_AVAILABLE = False
    warnings.warn(
        "gradio not installed. "
        "Install with: pip install gradio"
    )

from brain import memory_layer as ml


def is_gradio_available() -> bool:
    """Check if gradio is available."""
    return _GRADIO_AVAILABLE


def get_gradio_status() -> str:
    """Get status of gradio integration."""
    if _GRADIO_AVAILABLE:
        return "🟡 Gradio available"
    return "⚪ Gradio not installed"


def gradio_memory_add(text: str, namespace: str = "gradio") -> str:
    """Add memory using Gradio format."""
    full_text = f"[gradio] {text}"
    return ml.mem_add(full_text, ns=namespace)


def gradio_memory_search(query: str, namespace: str = "gradio", k: int = 3) -> list:
    """Search memory using Gradio query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def gradio_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[gradio] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
