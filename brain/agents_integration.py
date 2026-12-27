"""livekit/agents integration for OKTIMAS.

livekit/agents (Apache Software License) [1062] — optional Python package bridge with OKTIMAS memory.
https://github.com/livekit/agents

License: Apache Software License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_AGENTS_AVAILABLE = False
_AGENTS_IMPORT_ERROR = None
try:
    import livekit.agents  # type: ignore
    _AGENTS_AVAILABLE = True
    _AGENTS_IMPORT_ERROR = None
except BaseException as exc:
    _AGENTS_AVAILABLE = False
    _AGENTS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.agents")
_ENV_REQUIRED = ()


def is_agents_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _AGENTS_AVAILABLE


def agents_memory_add(text: str, namespace: str = "agents") -> str:
    """Store a note in the OKTIMAS memory layer under the livekit/agents namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agents_memory_search(query: str, namespace: str = "agents", k: int = 3) -> list:
    """Search OKTIMAS memory for livekit/agents notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agents_get_info() -> dict:
    """Return livekit/agents integration info for discovery/registry."""
    info = {
        "name": "livekit/agents",
        "repo": "https://github.com/livekit/agents",
        "license": "Apache Software License",
        "package": "livekit-agents",
        "available": _AGENTS_AVAILABLE,
        "load_error": _AGENTS_IMPORT_ERROR,
        "capabilities": [
            "is_agents_available",
            "agents_memory_add",
            "agents_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_agents_available",
    "agents_memory_add",
    "agents_memory_search",
    "agents_get_info",
]

if _AGENTS_AVAILABLE:
    _logger.info("livekit/agents integration loaded")
else:
    _logger.debug("livekit/agents not available - no-op bridge")
