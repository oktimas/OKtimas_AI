"""Mesa integration for OKTIMAS.

Mesa (Apache 2.0) [1174] — optional Python package bridge with OKTIMAS memory.
https://github.com/mesa/mesa

License: Apache 2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MESA_2_AVAILABLE = False
_MESA_2_IMPORT_ERROR = None
try:
    import mesa  # type: ignore
    _MESA_2_AVAILABLE = True
    _MESA_2_IMPORT_ERROR = None
except BaseException as exc:
    _MESA_2_AVAILABLE = False
    _MESA_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.mesa_2")
_ENV_REQUIRED = ()


def is_mesa_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MESA_2_AVAILABLE


def mesa_2_memory_add(text: str, namespace: str = "mesa_2") -> str:
    """Store a note in the OKTIMAS memory layer under the Mesa namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mesa_2_memory_search(query: str, namespace: str = "mesa_2", k: int = 3) -> list:
    """Search OKTIMAS memory for Mesa notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mesa_2_get_info() -> dict:
    """Return Mesa integration info for discovery/registry."""
    info = {
        "name": "Mesa",
        "repo": "https://github.com/mesa/mesa",
        "license": "Apache 2.0",
        "package": "Mesa",
        "available": _MESA_2_AVAILABLE,
        "load_error": _MESA_2_IMPORT_ERROR,
        "capabilities": [
            "is_mesa_2_available",
            "mesa_2_memory_add",
            "mesa_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_mesa_2_available",
    "mesa_2_memory_add",
    "mesa_2_memory_search",
    "mesa_2_get_info",
]

if _MESA_2_AVAILABLE:
    _logger.info("Mesa integration loaded")
else:
    _logger.debug("Mesa not available - no-op bridge")
