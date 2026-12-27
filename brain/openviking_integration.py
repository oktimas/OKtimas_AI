"""OpenViking integration for OKTIMAS.

OpenViking (AGPL-3.0) [4] — optional Python package bridge with OKTIMAS memory.
https://github.com/volcengine/OpenViking

License: AGPL-3.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OPENVIKING_AVAILABLE = False
_OPENVIKING_IMPORT_ERROR = None
try:
    import openviking  # type: ignore
    _OPENVIKING_AVAILABLE = True
    _OPENVIKING_IMPORT_ERROR = None
except BaseException as exc:
    _OPENVIKING_AVAILABLE = False
    _OPENVIKING_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.openviking")
_ENV_REQUIRED = ('OPENVIKING_URL',)


def is_openviking_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OPENVIKING_AVAILABLE


def openviking_memory_add(text: str, namespace: str = "openviking") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenViking namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openviking_memory_search(query: str, namespace: str = "openviking", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenViking notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openviking_get_info() -> dict:
    """Return OpenViking integration info for discovery/registry."""
    info = {
        "name": "OpenViking",
        "repo": "https://github.com/volcengine/OpenViking",
        "license": "AGPL-3.0",
        "package": "openviking",
        "available": _OPENVIKING_AVAILABLE,
        "load_error": _OPENVIKING_IMPORT_ERROR,
        "capabilities": [
            "is_openviking_available",
            "openviking_memory_add",
            "openviking_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_openviking_available",
    "openviking_memory_add",
    "openviking_memory_search",
    "openviking_get_info",
]

if _OPENVIKING_AVAILABLE:
    _logger.info("OpenViking integration loaded")
else:
    _logger.debug("OpenViking not available - no-op bridge")
