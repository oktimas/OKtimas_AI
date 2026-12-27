"""Pipecat integration for OKTIMAS.

Provides select Pipecat capabilities integrated into the OKTIMAS framework.
Pipecat is an open-source SDK for building voice AI assistants.

License: MIT (compatible with OKTIMAS)
"""

from __future__ import annotations

from importlib.metadata import PackageNotFoundError, version

try:
    _PIPECAT_VERSION = version("pipecat-ai")
except PackageNotFoundError:
    _PIPECAT_VERSION = None


def is_pipecat_available() -> bool:
    """Report whether the official Pipecat distribution is installed."""
    return _PIPECAT_VERSION is not None


def pipecat_get_info() -> dict:
    """Return upstream metadata without implying a running voice pipeline."""
    return {
        "name": "Pipecat",
        "repo": "https://github.com/pipecat-ai/pipecat",
        "license": "BSD-2-Clause",
        "available": is_pipecat_available(),
        "version": _PIPECAT_VERSION,
        "pipeline_running": None,
        "capabilities": ["memory_add", "memory_search"],
    }


def pipecat_add_memory(text: str, namespace: str = "pipecat") -> str:
    """Store Pipecat-related knowledge in OKTIMAS memory."""
    from brain import memory_layer as ml

    return ml.mem_add(f"[pipecat] {text}", ns=namespace)


def pipecat_search_memory(
    query: str, namespace: str = "pipecat", k: int = 3
) -> list:
    """Search Pipecat-related knowledge in OKTIMAS memory."""
    from brain import memory_layer as ml

    raw = ml.mem_search(query, ns=namespace, k=k)
    return [
        {"text": line.split(": ", 1)[-1] if ": " in line else line}
        for line in (raw or "").splitlines()
        if line.strip().startswith("M-")
    ]


def pipecat_tool(
    op: str = "info", text: str = "", query: str = "",
    namespace: str = "pipecat", k: int = 3,
):
    if op == "info":
        return pipecat_get_info()
    if op == "add":
        return pipecat_add_memory(text, namespace)
    if op == "search":
        return pipecat_search_memory(query, namespace, k)
    raise ValueError("op must be one of: info, add, search")


__all__ = [
    "is_pipecat_available",
    "pipecat_get_info",
    "pipecat_add_memory",
    "pipecat_search_memory",
    "pipecat_tool",
]
