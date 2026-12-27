"""LlamaIndex integration for OKtimas — data framework support.

Provides OKtimas-native access to LlamaIndex's data indexing and query capabilities.
"""
from __future__ import annotations

import os
import warnings

_LLAMAINDEX_AVAILABLE = False
try:
    from llama_index.core import VectorStoreIndex
    _LLAMAINDEX_AVAILABLE = True
except Exception:
    _LLAMAINDEX_AVAILABLE = False
    warnings.warn(
        "llama-index not installed. "
        "Install with: pip install llama-index"
    )

from brain import memory_layer as ml


def is_llamaindex_available() -> bool:
    """Check if llama-index is available in the current environment."""
    return _LLAMAINDEX_AVAILABLE


def get_llamaindex_status() -> str:
    """Get status of llama-index integration."""
    if _LLAMAINDEX_AVAILABLE:
        return "🟡 LlamaIndex available"
    return "⚪ LlamaIndex not installed"


def llamaindex_memory_add(text: str, namespace: str = "llamaindex") -> str:
    """Add memory using LlamaIndex format, but stored in OKTIMAS memory layer."""
    full_text = f"[llamaindex] {text}"
    return ml.mem_add(full_text, ns=namespace)


def llamaindex_memory_search(query: str, namespace: str = "llamaindex", k: int = 3) -> list:
    """Search memory using LlamaIndex query format, using OKTIMAS memory layer."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def llamaindex_get_info() -> dict:
    """Discovery metadata for the LlamaIndex integration (registry contract)."""
    return {
        "name": "LlamaIndex",
        "available": _LLAMAINDEX_AVAILABLE,
        "status": get_llamaindex_status(),
        "namespace": "llamaindex",
        "source": "run-llama/llama_index",
        "repo": "https://github.com/run-llama/llama_index",
        "license": "MIT",
        "capabilities": ["is_llamaindex_available", "get_llamaindex_status",
                         "llamaindex_memory_add", "llamaindex_memory_search"],
    }


def llamaindex_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall (empire kernel compatible)."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[llamaindex] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)