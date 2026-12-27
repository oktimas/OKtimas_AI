"""MongoDB integration for OKtimas — Database.

Provides OKtimas-native access to MongoDB's database.
"""
from __future__ import annotations

import os
import warnings

_MONGODB_AVAILABLE = False
try:
    import pymongo
    _MONGODB_AVAILABLE = True
except Exception:  # optional dep: ImportError + runtime loader errors:
    _MONGODB_AVAILABLE = False
    warnings.warn(
        "pymongo not installed." " Install with: pip install pymongo"
    )

from brain import memory_layer as ml


def is_mongodb_available() -> bool:
    """Check if mongodb is available."""
    return _MONGODB_AVAILABLE


def get_mongodb_status() -> str:
    """Get status of mongodb integration."""
    if _MONGODB_AVAILABLE:
        return "🟡 MongoDB available"
    return "⚪ MongoDB not installed"


def mongodb_memory_add(text: str, namespace: str = "mongodb") -> str:
    """Add memory using MongoDB format."""
    full_text = f"[mongodb] {text}"
    return ml.mem_add(full_text, ns=namespace)


def mongodb_memory_search(query: str, namespace: str = "mongodb", k: int = 3) -> list:
    """Search memory using MongoDB query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def mongodb_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[mongodb] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
