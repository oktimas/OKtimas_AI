"""openlit integration for OKTIMAS.

openlit (Apache-2.0) [1483] — optional Python package bridge with OKTIMAS memory.
https://github.com/openlit/openlit

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OPENLIT_2_AVAILABLE = False
_OPENLIT_2_IMPORT_ERROR = None
try:
    import openlit  # type: ignore
    _OPENLIT_2_AVAILABLE = True
    _OPENLIT_2_IMPORT_ERROR = None
except BaseException as exc:
    _OPENLIT_2_AVAILABLE = False
    _OPENLIT_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.openlit_2")
_ENV_REQUIRED = ()


def is_openlit_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OPENLIT_2_AVAILABLE


def openlit_2_memory_add(text: str, namespace: str = "openlit_2") -> str:
    """Store a note in the OKTIMAS memory layer under the openlit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openlit_2_memory_search(query: str, namespace: str = "openlit_2", k: int = 3) -> list:
    """Search OKTIMAS memory for openlit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openlit_2_get_info() -> dict:
    """Return openlit integration info for discovery/registry."""
    info = {
        "name": "openlit",
        "repo": "https://github.com/openlit/openlit",
        "license": "Apache-2.0",
        "package": "openlit",
        "available": _OPENLIT_2_AVAILABLE,
        "load_error": _OPENLIT_2_IMPORT_ERROR,
        "capabilities": [
            "is_openlit_2_available",
            "openlit_2_memory_add",
            "openlit_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_openlit_2_available",
    "openlit_2_memory_add",
    "openlit_2_memory_search",
    "openlit_2_get_info",
]

if _OPENLIT_2_AVAILABLE:
    _logger.info("openlit integration loaded")
else:
    _logger.debug("openlit not available - no-op bridge")
