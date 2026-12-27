"""AgentPilot integration for OKTIMAS.

AgentPilot (AGPL-3.0) [41] — optional Python package bridge with OKTIMAS memory.
https://github.com/jbexta/AgentPilot

License: AGPL-3.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_AGENTPILOT_AVAILABLE = False
_AGENTPILOT_IMPORT_ERROR = None
try:
    import agentpilot  # type: ignore
    _AGENTPILOT_AVAILABLE = True
    _AGENTPILOT_IMPORT_ERROR = None
except BaseException as exc:
    _AGENTPILOT_AVAILABLE = False
    _AGENTPILOT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.agentpilot")
_ENV_REQUIRED = ('AGENTPILOT_URL',)


def is_agentpilot_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _AGENTPILOT_AVAILABLE


def agentpilot_memory_add(text: str, namespace: str = "agentpilot") -> str:
    """Store a note in the OKTIMAS memory layer under the AgentPilot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentpilot_memory_search(query: str, namespace: str = "agentpilot", k: int = 3) -> list:
    """Search OKTIMAS memory for AgentPilot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentpilot_get_info() -> dict:
    """Return AgentPilot integration info for discovery/registry."""
    info = {
        "name": "AgentPilot",
        "repo": "https://github.com/jbexta/AgentPilot",
        "license": "AGPL-3.0",
        "package": "agentpilot",
        "available": _AGENTPILOT_AVAILABLE,
        "load_error": _AGENTPILOT_IMPORT_ERROR,
        "capabilities": [
            "is_agentpilot_available",
            "agentpilot_memory_add",
            "agentpilot_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_agentpilot_available",
    "agentpilot_memory_add",
    "agentpilot_memory_search",
    "agentpilot_get_info",
]

if _AGENTPILOT_AVAILABLE:
    _logger.info("AgentPilot integration loaded")
else:
    _logger.debug("AgentPilot not available - no-op bridge")
