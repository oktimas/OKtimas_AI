"""spaCy integration for OKtimas — NLP Processing.

Provides OKtimas-native access to spaCy NLP processing.
"""
from __future__ import annotations

import os
import warnings

_SPACY_AVAILABLE = False
try:
    import spacy
    _SPACY_AVAILABLE = True
except Exception:
    _SPACY_AVAILABLE = False
    warnings.warn(
        "spaCy not installed. "
        "Install with: pip install spacy"
    )

from brain import memory_layer as ml


def is_spacy_available() -> bool:
    """Check if spaCy is available."""
    return _SPACY_AVAILABLE


def get_spacy_status() -> str:
    """Get status of spaCy integration."""
    if _SPACY_AVAILABLE:
        return "🟡 spaCy available"
    return "⚪ spaCy not installed"


def spacy_memory_add(text: str, namespace: str = "spacy") -> str:
    """Add memory using spaCy format."""
    full_text = f"[spacy] {text}"
    return ml.mem_add(full_text, ns=namespace)


def spacy_memory_search(query: str, namespace: str = "spacy", k: int = 3) -> list:
    """Search memory using spaCy query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def spacy_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[spacy] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)