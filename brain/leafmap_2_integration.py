"""opengeos/leafmap integration for OKTIMAS.

opengeos/leafmap (MIT license) [1282] — optional Python package bridge with OKTIMAS memory.
https://github.com/opengeos/leafmap

License: MIT license. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LEAFMAP_2_AVAILABLE = False
_LEAFMAP_2_IMPORT_ERROR = None
try:
    import leafmap  # type: ignore
    _LEAFMAP_2_AVAILABLE = True
    _LEAFMAP_2_IMPORT_ERROR = None
except BaseException as exc:
    _LEAFMAP_2_AVAILABLE = False
    _LEAFMAP_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.leafmap_2")
_ENV_REQUIRED = ()


def is_leafmap_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LEAFMAP_2_AVAILABLE


def leafmap_2_memory_add(text: str, namespace: str = "leafmap_2") -> str:
    """Store a note in the OKTIMAS memory layer under the opengeos/leafmap namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def leafmap_2_memory_search(query: str, namespace: str = "leafmap_2", k: int = 3) -> list:
    """Search OKTIMAS memory for opengeos/leafmap notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def leafmap_2_get_info() -> dict:
    """Return opengeos/leafmap integration info for discovery/registry."""
    info = {
        "name": "opengeos/leafmap",
        "repo": "https://github.com/opengeos/leafmap",
        "license": "MIT license",
        "package": "leafmap",
        "available": _LEAFMAP_2_AVAILABLE,
        "load_error": _LEAFMAP_2_IMPORT_ERROR,
        "capabilities": [
            "is_leafmap_2_available",
            "leafmap_2_memory_add",
            "leafmap_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_leafmap_2_available",
    "leafmap_2_memory_add",
    "leafmap_2_memory_search",
    "leafmap_2_get_info",
]

if _LEAFMAP_2_AVAILABLE:
    _logger.info("opengeos/leafmap integration loaded")
else:
    _logger.debug("opengeos/leafmap not available - no-op bridge")
