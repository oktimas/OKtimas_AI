"""AgentLab integration for OKTIMAS.

AgentLab (Apache-2.0) [B208] — optional Python package bridge with OKTIMAS memory.
https://github.com/ServiceNow/AgentLab

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_AGENTLAB_AVAILABLE = False
_AGENTLAB_IMPORT_ERROR = None
try:
    import agentlab  # type: ignore
    _AGENTLAB_AVAILABLE = True
    _AGENTLAB_IMPORT_ERROR = None
except Exception as exc:
    _AGENTLAB_AVAILABLE = False
    _AGENTLAB_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.agentlab")
_ENV_REQUIRED = ()


def is_agentlab_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _AGENTLAB_AVAILABLE


def agentlab_memory_add(text: str, namespace: str = "agentlab") -> str:
    """Store a note in the OKTIMAS memory layer under the AgentLab namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentlab_memory_search(query: str, namespace: str = "agentlab", k: int = 3) -> list:
    """Search OKTIMAS memory for AgentLab notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentlab_get_info() -> dict:
    """Return AgentLab integration info for discovery/registry."""
    info = {
        "name": "AgentLab",
        "repo": "https://github.com/ServiceNow/AgentLab",
        "license": "Apache-2.0",
        "package": "agentlab",
        "available": _AGENTLAB_AVAILABLE,
        "load_error": _AGENTLAB_IMPORT_ERROR,
        "capabilities": [
            "is_agentlab_available",
            "agentlab_memory_add",
            "agentlab_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_agentlab_available",
    "agentlab_memory_add",
    "agentlab_memory_search",
    "agentlab_get_info",
]

if _AGENTLAB_AVAILABLE:
    _logger.info("AgentLab integration loaded")
else:
    _logger.debug("AgentLab not available - no-op bridge")
