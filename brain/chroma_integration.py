"""Chroma integration for OKtimas — Vector database support.

Provides OKtimas-native access to Chroma's vector database for similarity search.
"""
from __future__ import annotations

import importlib.util

from brain import memory_layer as ml


def is_chroma_available() -> bool:
    """Check if chromadb is installed without importing it at boot.

    ``find_spec`` answers the availability question without placing chromadb
    in ``sys.modules``. This keeps the house ``chroma_native`` layer honest:
    it must work with zero upstream package imports.
    """
    try:
        return importlib.util.find_spec("chromadb") is not None
    except (ImportError, ValueError):
        return False


def get_chroma_status() -> str:
    """Get status of chroma integration."""
    if is_chroma_available():
        return "🟡 Chroma available"
    return "⚪ Chroma not installed"


def chroma_memory_add(text: str, namespace: str = "chroma") -> str:
    """Add memory using Chroma format, but stored in OKTIMAS memory layer."""
    full_text = f"[chroma] {text}"
    return ml.mem_add(full_text, ns=namespace)


def chroma_memory_search(query: str, namespace: str = "chroma", k: int = 3) -> list:
    """Search memory using Chroma query format, using OKTIMAS memory layer."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def chroma_get_info() -> dict:
    """Discovery metadata for the Chroma integration (registry contract)."""
    return {
        "name": "Chroma",
        "available": is_chroma_available(),
        "namespace": "chroma",
        "source": "chroma-core/chroma",
        "repo": "https://github.com/chroma-core/chroma",
        "license": "MIT",
        "capabilities": ["is_chroma_available", "get_chroma_status",
                         "chroma_memory_add", "chroma_memory_search"],
    }


def chroma_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall (empire kernel compatible)."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[chroma] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)