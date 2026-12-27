"""Moby integration for OKTIMAS.

Moby (Apache-2.0) [341] — optional Python package bridge with OKTIMAS memory.
https://github.com/moby/moby

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MOBY_AVAILABLE = False
_MOBY_IMPORT_ERROR = None
try:
    import docker  # type: ignore
    _MOBY_AVAILABLE = True
    _MOBY_IMPORT_ERROR = None
except Exception as exc:
    _MOBY_AVAILABLE = False
    _MOBY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.moby")
_ENV_REQUIRED = ()


def is_moby_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MOBY_AVAILABLE


def moby_memory_add(text: str, namespace: str = "moby") -> str:
    """Store a note in the OKTIMAS memory layer under the Moby namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def moby_memory_search(query: str, namespace: str = "moby", k: int = 3) -> list:
    """Search OKTIMAS memory for Moby notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def moby_get_info() -> dict:
    """Return Moby integration info for discovery/registry."""
    info = {
        "name": "Moby",
        "repo": "https://github.com/moby/moby",
        "license": "Apache-2.0",
        "package": "docker",
        "available": _MOBY_AVAILABLE,
        "load_error": _MOBY_IMPORT_ERROR,
        "capabilities": [
            "is_moby_available",
            "moby_memory_add",
            "moby_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_moby_available",
    "moby_memory_add",
    "moby_memory_search",
    "moby_get_info",
]

if _MOBY_AVAILABLE:
    _logger.info("Moby integration loaded")
else:
    _logger.debug("Moby not available - no-op bridge")
