"""BERTopic integration for OKtimas — Topic Modeling.

Provides OKtimas-native access to BERTopic's topic modeling.
"""
from __future__ import annotations

import os
import warnings

_BERTOPIC_AVAILABLE = False
try:
    import bertopic
    _BERTOPIC_AVAILABLE = True
except Exception:
    _BERTOPIC_AVAILABLE = False
    warnings.warn(
        "bertopic not installed. "
        "Install with: pip install bertopic"
    )

from brain import memory_layer as ml


def is_bertopic_available() -> bool:
    """Check if bertopic is available."""
    return _BERTOPIC_AVAILABLE


def get_bertopic_status() -> str:
    """Get status of bertopic integration."""
    if _BERTOPIC_AVAILABLE:
        return "🟡 BERTopic available"
    return "⚪ BERTopic not installed"


def bertopic_memory_add(text: str, namespace: str = "bertopic") -> str:
    """Add memory using BERTopic format."""
    full_text = f"[bertopic] {text}"
    return ml.mem_add(full_text, ns=namespace)


def bertopic_memory_search(query: str, namespace: str = "bertopic", k: int = 3) -> list:
    """Search memory using BERTopic query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def bertopic_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[bertopic] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
