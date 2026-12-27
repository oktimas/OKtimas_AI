"""fastText integration for OKtimas — Word Vectors.

Provides OKtimas-native access to fastText's word vectors.
"""
from __future__ import annotations

import os
import warnings

_FASTTEXT_AVAILABLE = False
try:
    import fasttext
    _FASTTEXT_AVAILABLE = True
except Exception:
    _FASTTEXT_AVAILABLE = False
    warnings.warn(
        "fasttext not installed. "
        "Install with: pip install fasttext"
    )

from brain import memory_layer as ml


def is_fasttext_available() -> bool:
    """Check if fasttext is available."""
    return _FASTTEXT_AVAILABLE


def get_fasttext_status() -> str:
    """Get status of fasttext integration."""
    if _FASTTEXT_AVAILABLE:
        return "🟡 fastText available"
    return "⚪ fastText not installed"


def fasttext_memory_add(text: str, namespace: str = "fasttext") -> str:
    """Add memory using fastText format."""
    full_text = f"[fasttext] {text}"
    return ml.mem_add(full_text, ns=namespace)


def fasttext_memory_search(query: str, namespace: str = "fasttext", k: int = 3) -> list:
    """Search memory using fastText query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def fasttext_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[fasttext] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
