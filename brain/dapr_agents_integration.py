"""Dapr Agents integration for OKTIMAS.

Dapr Agents (Apache Software License) [244] — optional Python package bridge with OKTIMAS memory.
https://github.com/dapr/dapr-agents

License: Apache Software License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DAPR_AGENTS_AVAILABLE = False
_DAPR_AGENTS_IMPORT_ERROR = None
try:
    import dapr_agents  # type: ignore
    _DAPR_AGENTS_AVAILABLE = True
    _DAPR_AGENTS_IMPORT_ERROR = None
except BaseException as exc:
    _DAPR_AGENTS_AVAILABLE = False
    _DAPR_AGENTS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.dapr_agents")
_ENV_REQUIRED = ('DAPR_AGENTS_URL',)


def is_dapr_agents_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DAPR_AGENTS_AVAILABLE


def dapr_agents_memory_add(text: str, namespace: str = "dapr_agents") -> str:
    """Store a note in the OKTIMAS memory layer under the Dapr Agents namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dapr_agents_memory_search(query: str, namespace: str = "dapr_agents", k: int = 3) -> list:
    """Search OKTIMAS memory for Dapr Agents notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dapr_agents_get_info() -> dict:
    """Return Dapr Agents integration info for discovery/registry."""
    info = {
        "name": "Dapr Agents",
        "repo": "https://github.com/dapr/dapr-agents",
        "license": "Apache Software License",
        "package": "dapr-agents",
        "available": _DAPR_AGENTS_AVAILABLE,
        "load_error": _DAPR_AGENTS_IMPORT_ERROR,
        "capabilities": [
            "is_dapr_agents_available",
            "dapr_agents_memory_add",
            "dapr_agents_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_dapr_agents_available",
    "dapr_agents_memory_add",
    "dapr_agents_memory_search",
    "dapr_agents_get_info",
]

if _DAPR_AGENTS_AVAILABLE:
    _logger.info("Dapr Agents integration loaded")
else:
    _logger.debug("Dapr Agents not available - no-op bridge")
