"""agentset integration for OKTIMAS.

agentset (MIT) [126] — optional Python package bridge with OKTIMAS memory.
https://github.com/agentset-ai/agentset

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_AGENTSET_AVAILABLE = False
_AGENTSET_IMPORT_ERROR = None
try:
    import agentset  # type: ignore
    _AGENTSET_AVAILABLE = True
    _AGENTSET_IMPORT_ERROR = None
except BaseException as exc:
    _AGENTSET_AVAILABLE = False
    _AGENTSET_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.agentset")
_ENV_REQUIRED = ('AGENTSET_URL',)


def is_agentset_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _AGENTSET_AVAILABLE


def agentset_memory_add(text: str, namespace: str = "agentset") -> str:
    """Store a note in the OKTIMAS memory layer under the agentset namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentset_memory_search(query: str, namespace: str = "agentset", k: int = 3) -> list:
    """Search OKTIMAS memory for agentset notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentset_get_info() -> dict:
    """Return agentset integration info for discovery/registry."""
    info = {
        "name": "agentset",
        "repo": "https://github.com/agentset-ai/agentset",
        "license": "MIT",
        "package": "agentset",
        "available": _AGENTSET_AVAILABLE,
        "load_error": _AGENTSET_IMPORT_ERROR,
        "capabilities": [
            "is_agentset_available",
            "agentset_memory_add",
            "agentset_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_agentset_available",
    "agentset_memory_add",
    "agentset_memory_search",
    "agentset_get_info",
]

if _AGENTSET_AVAILABLE:
    _logger.info("agentset integration loaded")
else:
    _logger.debug("agentset not available - no-op bridge")
