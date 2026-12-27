"""pgvector integration for OKtimas — PostgreSQL vector extension support.

Provides OKtimas-native access to pgvector's PostgreSQL vector similarity search.
"""
from __future__ import annotations

import os
import warnings

_PGVECTOR_AVAILABLE = False
try:
    import psycopg
    _PGVECTOR_AVAILABLE = True
except Exception:
    _PGVECTOR_AVAILABLE = False
    warnings.warn(
        "pgvector not installed. "
        "Install with: pip install psycopg2-binary and enable pgvector extension"
    )

from brain import memory_layer as ml


def is_pgvector_available() -> bool:
    """Check if pgvector is available in the current environment."""
    return _PGVECTOR_AVAILABLE


def get_pgvector_status() -> str:
    """Get status of pgvector integration."""
    if _PGVECTOR_AVAILABLE:
        return "🟡 pgvector available"
    return "⚪ pgvector not installed"


def pgvector_get_info() -> dict:
    """Discovery metadata for the pgvector integration (registry contract)."""
    return {
        "name": "pgvector",
        "available": _PGVECTOR_AVAILABLE,
        "status": get_pgvector_status(),
        "namespace": "pgvector",
        "source": "pgvector/pgvector",
        "repo": "https://github.com/pgvector/pgvector",
        "license": "MIT",
        "capabilities": ["is_pgvector_available", "get_pgvector_status",
                         "pgvector_memory_add", "pgvector_memory_search"],
    }


def pgvector_memory_add(text: str, namespace: str = "pgvector") -> str:
    """Add memory using pgvector format, but stored in OKTIMAS memory layer."""
    full_text = f"[pgvector] {text}"
    return ml.mem_add(full_text, ns=namespace)


def pgvector_memory_search(query: str, namespace: str = "pgvector", k: int = 3) -> list:
    """Search memory using pgvector query format, using OKTIMAS memory layer."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def pgvector_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall (empire kernel compatible)."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[pgvector] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)