"""MinIO integration for OKtimas — Object storage support.

Provides OKtimas-native access to MinIO's object storage.
"""
from __future__ import annotations

import os
import warnings

_MINIO_AVAILABLE = False
try:
    import minio
    _MINIO_AVAILABLE = True
except Exception:
    _MINIO_AVAILABLE = False
    warnings.warn(
        "minio not installed. "
        "Install with: pip install minio"
    )

from brain import memory_layer as ml


def is_minio_available() -> bool:
    """Check if minio is available."""
    return _MINIO_AVAILABLE


def get_minio_status() -> str:
    """Get status of minio integration."""
    if _MINIO_AVAILABLE:
        return "🟡 MinIO available"
    return "⚪ MinIO not installed"


def minio_get_info() -> dict:
    """Return Minio integration info for discovery/registry."""
    return {
        "name": "Minio",
        "available": _MINIO_AVAILABLE,
        "status": get_minio_status(),
        "capabilities": [
            "is_minio_available",
            "minio_memory_add",
            "minio_memory_search",
            "minio_record_output",
        ],
    }


def minio_memory_add(text: str, namespace: str = "minio") -> str:
    """Add memory using MinIO format."""
    full_text = f"[minio] {text}"
    return ml.mem_add(full_text, ns=namespace)


def minio_memory_search(query: str, namespace: str = "minio", k: int = 3) -> list:
    """Search memory using MinIO query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def minio_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[minio] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
