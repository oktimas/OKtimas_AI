"""Flowise integration for OKTIMAS.

Provides select Flowise capabilities integrated into the OKTIMAS framework.
Flowise is a drag-and-drop LLM workflow builder.

License: Apache-2.0 core + enterprise/commercial exclusions; no upstream code copied
Original: https://github.com/FlowiseAI/Flowise
"""

from __future__ import annotations

import logging

# Flowise integration - only load if available
_FLOWISE_AVAILABLE = False

try:
    # Flowise has its own package
    from flowise import Flowise
    _FLOWISE_AVAILABLE = True
except Exception:
    try:
        import flowise
        _FLOWISE_AVAILABLE = True
    except Exception:
        _FLOWISE_AVAILABLE = False

_logger = logging.getLogger("oktimas.flowise")


def is_flowise_available() -> bool:
    """Check if Flowise is available in the current environment."""
    return _FLOWISE_AVAILABLE


def create_flowise_workflow(workflow_name, **kwargs):
    """Not integrated; never fabricate a Flowise workflow."""
    return None


def flowise_memory_add(text: str, namespace: str = "flowise") -> str:
    """Add memory using Flowise format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def flowise_memory_search(query: str, namespace: str = "flowise", k: int = 3) -> list:
    """Search memory using Flowise query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def flowise_get_info() -> dict:
    """Return Flowise integration info for discovery/registry."""
    return {
        "name": "Flowise",
        "repo": "https://github.com/FlowiseAI/Flowise",
        "license": "Apache-2.0 core + enterprise/commercial exclusions",
        "available": _FLOWISE_AVAILABLE,
        "capabilities": [
            "is_flowise_available",
            # workflow creation not registered; no fake integration_loaded
            "flowise_memory_add",
            "flowise_memory_search",
        ],
    }


# Export key symbols for easy importing
__all__ = [
    "is_flowise_available",
    "flowise_get_info",
    "create_flowise_workflow",
    "flowise_memory_add",
    "flowise_memory_search",
]

# Log integration status
if _FLOWISE_AVAILABLE:
    _logger.info("Flowise integration loaded successfully")
else:
    pass  # no-op fallback
