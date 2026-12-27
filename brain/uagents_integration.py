"""uAgents integration for OKTIMAS.

uAgents (Apache 2.0) [224] — optional Python package bridge with OKTIMAS memory.
https://github.com/fetchai/uAgents

License: Apache 2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_UAGENTS_AVAILABLE = False
_UAGENTS_IMPORT_ERROR = None
try:
    import uagents  # type: ignore
    _UAGENTS_AVAILABLE = True
    _UAGENTS_IMPORT_ERROR = None
except BaseException as exc:
    _UAGENTS_AVAILABLE = False
    _UAGENTS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.uagents")
_ENV_REQUIRED = ('UAGENTS_URL',)


def is_uagents_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _UAGENTS_AVAILABLE


def uagents_memory_add(text: str, namespace: str = "uagents") -> str:
    """Store a note in the OKTIMAS memory layer under the uAgents namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def uagents_memory_search(query: str, namespace: str = "uagents", k: int = 3) -> list:
    """Search OKTIMAS memory for uAgents notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def uagents_get_info() -> dict:
    """Return uAgents integration info for discovery/registry."""
    info = {
        "name": "uAgents",
        "repo": "https://github.com/fetchai/uAgents",
        "license": "Apache 2.0",
        "package": "uagents",
        "available": _UAGENTS_AVAILABLE,
        "load_error": _UAGENTS_IMPORT_ERROR,
        "capabilities": [
            "is_uagents_available",
            "uagents_memory_add",
            "uagents_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_uagents_available",
    "uagents_memory_add",
    "uagents_memory_search",
    "uagents_get_info",
]

if _UAGENTS_AVAILABLE:
    _logger.info("uAgents integration loaded")
else:
    _logger.debug("uAgents not available - no-op bridge")
