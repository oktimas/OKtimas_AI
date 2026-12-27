"""AgentScope integration for OKTIMAS.

Provides AgentScope capabilities integrated into the OKTIMAS framework.
Multi-agent framework by ModelScope

License: Apache-2.0 (integrated as optional dependency)
Original: https://github.com/modelscope/agentscope
"""

from __future__ import annotations

import logging
import os

# AgentScope integration - only load if available
_AGENTSCOPE_AVAILABLE = False
_AGENTSCOPE_IMPORT_ERROR = None
try:
    import agentscope
    _AGENTSCOPE_AVAILABLE = True
    _AGENTSCOPE_IMPORT_ERROR = None
except Exception as exc:
    _AGENTSCOPE_AVAILABLE = False
    _AGENTSCOPE_IMPORT_ERROR = f"{type(exc).__name__}: {exc}"


_logger = logging.getLogger("oktimas.agentscope")


def is_agentscope_available() -> bool:
    """Check if AgentScope is available in the current environment."""
    return _AGENTSCOPE_AVAILABLE


def agentscope_memory_add(text: str, namespace: str = "agentscope") -> str:
    """Add memory using AgentScope namespace, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentscope_memory_search(query: str, namespace: str = "agentscope", k: int = 3) -> list:
    """Search memory using AgentScope query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentscope_get_info() -> dict:
    """Return AgentScope integration info for discovery/registry."""
    info = {
        "name": "AgentScope",
        "repo": "https://github.com/modelscope/agentscope",
        "license": "Apache-2.0",
        "available": _AGENTSCOPE_AVAILABLE,
        "load_error": _AGENTSCOPE_IMPORT_ERROR,
        "capabilities": [
            "is_agentscope_available",
            "agentscope_memory_add",
            "agentscope_memory_search",
        ],
    }

    return info


__all__ = [
    "is_agentscope_available",
    "agentscope_memory_add",
    "agentscope_memory_search",
    "agentscope_get_info",
]

if _AGENTSCOPE_AVAILABLE:
    _logger.info("AgentScope integration loaded successfully")
else:
    _logger.debug("AgentScope not available - integration will be no-op")
