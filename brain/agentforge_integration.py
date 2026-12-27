"""AgentForge integration for OKTIMAS.

AgentForge (GPL-3.0) [19] — optional Python package bridge with OKTIMAS memory.
https://github.com/DataBassGit/AgentForge

License: GPL-3.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_AGENTFORGE_AVAILABLE = False
_AGENTFORGE_IMPORT_ERROR = None
try:
    import agentforge  # type: ignore
    _AGENTFORGE_AVAILABLE = True
    _AGENTFORGE_IMPORT_ERROR = None
except BaseException as exc:
    _AGENTFORGE_AVAILABLE = False
    _AGENTFORGE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.agentforge")
_ENV_REQUIRED = ('AGENTFORGE_URL',)


def is_agentforge_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _AGENTFORGE_AVAILABLE


def agentforge_memory_add(text: str, namespace: str = "agentforge") -> str:
    """Store a note in the OKTIMAS memory layer under the AgentForge namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentforge_memory_search(query: str, namespace: str = "agentforge", k: int = 3) -> list:
    """Search OKTIMAS memory for AgentForge notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentforge_get_info() -> dict:
    """Return AgentForge integration info for discovery/registry."""
    info = {
        "name": "AgentForge",
        "repo": "https://github.com/DataBassGit/AgentForge",
        "license": "GPL-3.0",
        "package": "agentforge",
        "available": _AGENTFORGE_AVAILABLE,
        "load_error": _AGENTFORGE_IMPORT_ERROR,
        "capabilities": [
            "is_agentforge_available",
            "agentforge_memory_add",
            "agentforge_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_agentforge_available",
    "agentforge_memory_add",
    "agentforge_memory_search",
    "agentforge_get_info",
]

if _AGENTFORGE_AVAILABLE:
    _logger.info("AgentForge integration loaded")
else:
    _logger.debug("AgentForge not available - no-op bridge")
