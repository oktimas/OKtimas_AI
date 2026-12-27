"""AgentDojo integration for OKTIMAS.

AgentDojo (MIT) [B214] — optional Python package bridge with OKTIMAS memory.
https://github.com/ethz-spylab/agentdojo

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_AGENTDOJO_AVAILABLE = False
_AGENTDOJO_IMPORT_ERROR = None
try:
    import agentdojo  # type: ignore
    _AGENTDOJO_AVAILABLE = True
    _AGENTDOJO_IMPORT_ERROR = None
except Exception as exc:
    _AGENTDOJO_AVAILABLE = False
    _AGENTDOJO_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.agentdojo")
_ENV_REQUIRED = ()


def is_agentdojo_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _AGENTDOJO_AVAILABLE


def agentdojo_memory_add(text: str, namespace: str = "agentdojo") -> str:
    """Store a note in the OKTIMAS memory layer under the AgentDojo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentdojo_memory_search(query: str, namespace: str = "agentdojo", k: int = 3) -> list:
    """Search OKTIMAS memory for AgentDojo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentdojo_get_info() -> dict:
    """Return AgentDojo integration info for discovery/registry."""
    info = {
        "name": "AgentDojo",
        "repo": "https://github.com/ethz-spylab/agentdojo",
        "license": "MIT",
        "package": "agentdojo",
        "available": _AGENTDOJO_AVAILABLE,
        "load_error": _AGENTDOJO_IMPORT_ERROR,
        "capabilities": [
            "is_agentdojo_available",
            "agentdojo_memory_add",
            "agentdojo_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_agentdojo_available",
    "agentdojo_memory_add",
    "agentdojo_memory_search",
    "agentdojo_get_info",
]

if _AGENTDOJO_AVAILABLE:
    _logger.info("AgentDojo integration loaded")
else:
    _logger.debug("AgentDojo not available - no-op bridge")
