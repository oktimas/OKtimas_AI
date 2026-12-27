"""Sentence-Transformers integration for OKtimas — Sentence Embeddings.

Provides OKtimas-native access to Sentence-Transformers sentence embeddings.
"""
from __future__ import annotations

import os
import warnings

_SENTENCE_TRANSFORMERS_AVAILABLE = False
try:
    from sentence_transformers import SentenceTransformer
    _SENTENCE_TRANSFORMERS_AVAILABLE = True
except Exception:
    _SENTENCE_TRANSFORMERS_AVAILABLE = False
    warnings.warn(
        "sentence-transformers not installed. "
        "Install with: pip install sentence-transformers"
    )

from brain import memory_layer as ml


def is_sentence_transformers_available() -> bool:
    """Check if sentence-transformers is available."""
    return _SENTENCE_TRANSFORMERS_AVAILABLE


def get_sentence_transformers_status() -> str:
    """Get status of sentence-transformers integration."""
    if _SENTENCE_TRANSFORMERS_AVAILABLE:
        return "🟡 Sentence-Transformers available"
    return "⚪ Sentence-Transformers not installed"


def sentence_transformers_memory_add(text: str, namespace: str = "sentence-transformers") -> str:
    """Add memory using Sentence-Transformers format."""
    full_text = f"[sentence-transformers] {text}"
    return ml.mem_add(full_text, ns=namespace)


def sentence_transformers_memory_search(query: str, namespace: str = "sentence-transformers", k: int = 3) -> list:
    """Search memory using Sentence-Transformers query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def sentence_transformers_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[sentence-transformers] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)