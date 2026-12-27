"""Unstructured integration for OKtimas — Document Unmolding.

Provides OKtimas-native access to Unstructured's document parsing.
"""
from __future__ import annotations

import os
import warnings

_UNSTRUCTURED_AVAILABLE = False
try:
    from unstructured.documents import parse
    _UNSTRUCTURED_AVAILABLE = True
except Exception:  # optional dep: ImportError + runtime loader errors:
    _UNSTRUCTURED_AVAILABLE = False
    warnings.warn(
        "unstructured not installed. Install with: pip install unstructured"
    )

from brain import memory_layer as ml


def is_unstructured_available() -> bool:
    """Check if unstructured is available."""
    return _UNSTRUCTURED_AVAILABLE


def get_unstructured_status() -> str:
    """Get status of unstructured integration."""
    if _UNSTRUCTURED_AVAILABLE:
        return "🟡 Unstructured available"
    return "⚪ Unstructured not installed"


def unstructured_memory_add(text: str, namespace: str = "unstructured") -> str:
    """Add memory using Unstructured format."""
    full_text = f"[unstructured] {text}"
    return ml.mem_add(full_text, ns=namespace)


def unstructured_memory_search(query: str, namespace: str = "unstructured", k: int = 3) -> list:
    """Search memory using Unstructured query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def unstructured_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[unstructured] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
