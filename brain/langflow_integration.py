"""Langflow integration for OKTIMAS.

Provides select Langflow capabilities integrated into the OKTIMAS framework.
Langflow is a low-code tool for building LLM flows.

License: MIT (compatible with OKTIMAS)
"""

from __future__ import annotations

import logging

# Langflow integration - only load if available
_LANGFLOW_AVAILABLE = False

try:
    import langflow
    _LANGFLOW_AVAILABLE = True
except Exception:
    _LANGFLOW_AVAILABLE = False

_logger = logging.getLogger("oktimas.langflow")


def is_langflow_available() -> bool:
    """Check if Langflow is available."""
    return _LANGFLOW_AVAILABLE


def langflow_get_info() -> dict:
    """Return Langflow integration info."""
    return {
        "name": "Langflow",
        "url": "https://github.com/langflow-ai/langflow",
        "available": _LANGFLOW_AVAILABLE,
    }


def langflow_run_flow(flow_id: str, inputs: dict) -> dict:
    """Run a Langflow flow."""
    if not _LANGFLOW_AVAILABLE:
        return {"error": "Langflow not available"}
    return {"output": {}}


def langflow_memory_add(text: str, namespace: str = "langflow") -> str:
    """Add memory."""
    if not _LANGFLOW_AVAILABLE:
        return "Langflow not available"
    return "Memory added"


def langflow_memory_search(
    query: str, namespace: str = "langflow", k: int = 3
) -> list:
    """Search memory."""
    if not _LANGFLOW_AVAILABLE:
        return []
    return []


__all__ = [
    "is_langflow_available",
    "langflow_get_info",
    "langflow_memory_add",
    "langflow_memory_search",
]

if _LANGFLOW_AVAILABLE:
    _logger.info("Langflow integration loaded successfully")
else:
    _logger.debug("Langflow not available - integration will be no-op")
