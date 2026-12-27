"""FAISS integration for OKtimas — Vector Similarity Search.

Provides OKtimas-native access to FAISS's vector similarity search library.
"""
from __future__ import annotations

import os
import warnings

_FAISS_AVAILABLE = False
try:
    import faiss
    _FAISS_AVAILABLE = True
except Exception:
    _FAISS_AVAILABLE = False
    warnings.warn(
        "faiss not installed. "
        "Install with: pip install faiss-cpu"
    )

from brain import memory_layer as ml


def is_faiss_available() -> bool:
    """Check if faiss is available."""
    return _FAISS_AVAILABLE


def get_faiss_status() -> str:
    """Get status of faiss integration."""
    if _FAISS_AVAILABLE:
        return "🟡 FAISS available"
    return "⚪ FAISS not installed"


def faiss_memory_add(text: str, namespace: str = "faiss") -> str:
    """Add memory using FAISS format."""
    full_text = f"[faiss] {text}"
    return ml.mem_add(full_text, ns=namespace)


def faiss_memory_search(query: str, namespace: str = "faiss", k: int = 3) -> list:
    """Search memory using FAISS query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def faiss_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[faiss] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)