"""Docling integration for OKtimas — Document Parsing.

Provides OKtimas-native access to Docling's document parsing.
"""
from __future__ import annotations

import os
import warnings

_DOCLING_AVAILABLE = False
try:
    from docling.document_converter import DocumentConverter
    _DOCLING_AVAILABLE = True
except Exception:
    _DOCLING_AVAILABLE = False
    warnings.warn(
        "docling not installed. "
        "Install with: pip install docling"
    )

from brain import memory_layer as ml


def is_docling_available() -> bool:
    """Check if docling is available."""
    return _DOCLING_AVAILABLE


def get_docling_status() -> str:
    """Get status of docling integration."""
    if _DOCLING_AVAILABLE:
        return "🟡 Docling available"
    return "⚪ Docling not installed"


def docling_memory_add(text: str, namespace: str = "docling") -> str:
    """Add memory using Docling format."""
    full_text = f"[docling] {text}"
    return ml.mem_add(full_text, ns=namespace)


def docling_memory_search(query: str, namespace: str = "docling", k: int = 3) -> list:
    """Search memory using Docling query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def docling_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[docling] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)