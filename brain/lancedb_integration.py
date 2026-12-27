"""LanceDB integration for OKtimas — Vector Database.

Provides OKtimas-native access to LanceDB's vector database.
"""
from __future__ import annotations

import os
import warnings

_LANCE_DB_AVAILABLE = False
try:
    import lancedb
    _LANCE_DB_AVAILABLE = True
except Exception:
    _LANCE_DB_AVAILABLE = False
    warnings.warn(
        "lancedb not installed. "
        "Install with: pip install lancedb"
    )

from brain import memory_layer as ml


def is_lancedb_available() -> bool:
    """Check if lancedb is available."""
    return _LANCE_DB_AVAILABLE


def get_lancedb_status() -> str:
    """Get status of lancedb integration."""
    if _LANCE_DB_AVAILABLE:
        return "🟡 LanceDB available"
    return "⚪ LanceDB not installed"


def lancedb_memory_add(text: str, namespace: str = "lancedb") -> str:
    """Add memory using LanceDB format."""
    full_text = f"[lancedb] {text}"
    return ml.mem_add(full_text, ns=namespace)


def lancedb_memory_search(query: str, namespace: str = "lancedb", k: int = 3) -> list:
    """Search memory using LanceDB query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def lancedb_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[lancedb] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
