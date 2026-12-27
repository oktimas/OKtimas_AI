"""LangSmith SDK integration for OKtimas — Observability support.

Provides OKtimas-native access to LangSmith's observability SDK.
"""
from __future__ import annotations

import os
import warnings

_LANGSMITH_SDK_AVAILABLE = False
try:
    import langsmith
    _LANGSMITH_SDK_AVAILABLE = True
except Exception:
    _LANGSMITH_SDK_AVAILABLE = False
    warnings.warn(
        "langsmith not installed. "
        "Install with: pip install langsmith"
    )

from brain import memory_layer as ml


def is_langsmith_sdk_available() -> bool:
    """Check if langsmith-sdk is available."""
    return _LANGSMITH_SDK_AVAILABLE


def get_langsmith_sdk_status() -> str:
    """Get status of langsmith-sdk integration."""
    if _LANGSMITH_SDK_AVAILABLE:
        return "🟡 LangSmith SDK available"
    return "⚪ LangSmith SDK not installed"


def langsmith_sdk_get_info() -> dict:
    """Return Langsmith Sdk integration info for discovery/registry."""
    return {
        "name": "Langsmith Sdk",
        "available": _LANGSMITH_SDK_AVAILABLE,
        "status": get_langsmith_sdk_status(),
        "capabilities": [
            "is_langsmith_sdk_available",
            "langsmith_sdk_memory_add",
            "langsmith_sdk_memory_search",
            "langsmith_sdk_record_output",
        ],
    }


def langsmith_sdk_memory_add(text: str, namespace: str = "langsmith_sdk") -> str:
    """Add memory using LangSmith SDK format."""
    full_text = f"[langsmith_sdk] {text}"
    return ml.mem_add(full_text, ns=namespace)


def langsmith_sdk_memory_search(query: str, namespace: str = "langsmith_sdk", k: int = 3) -> list:
    """Search memory using LangSmith SDK query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def langsmith_sdk_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[langsmith_sdk] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
