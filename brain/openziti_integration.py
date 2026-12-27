"""OpenZiti integration for OKTIMAS.

OpenZiti (Apache-2.0) [272] — optional Python package bridge with OKTIMAS memory.
https://github.com/openziti/ziti

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OPENZITI_AVAILABLE = False
_OPENZITI_IMPORT_ERROR = None
try:
    import openziti  # type: ignore
    _OPENZITI_AVAILABLE = True
    _OPENZITI_IMPORT_ERROR = None
except BaseException as exc:
    _OPENZITI_AVAILABLE = False
    _OPENZITI_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.openziti")
_ENV_REQUIRED = ('OPENZITI_URL',)


def is_openziti_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OPENZITI_AVAILABLE


def openziti_memory_add(text: str, namespace: str = "openziti") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenZiti namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openziti_memory_search(query: str, namespace: str = "openziti", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenZiti notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openziti_get_info() -> dict:
    """Return OpenZiti integration info for discovery/registry."""
    info = {
        "name": "OpenZiti",
        "repo": "https://github.com/openziti/ziti",
        "license": "Apache-2.0",
        "package": "openziti",
        "available": _OPENZITI_AVAILABLE,
        "load_error": _OPENZITI_IMPORT_ERROR,
        "capabilities": [
            "is_openziti_available",
            "openziti_memory_add",
            "openziti_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_openziti_available",
    "openziti_memory_add",
    "openziti_memory_search",
    "openziti_get_info",
]

if _OPENZITI_AVAILABLE:
    _logger.info("OpenZiti integration loaded")
else:
    _logger.debug("OpenZiti not available - no-op bridge")
