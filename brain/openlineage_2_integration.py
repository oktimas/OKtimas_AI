"""OpenLineage integration for OKTIMAS.

OpenLineage (Apache Software License) [1387] — optional Python package bridge with OKTIMAS memory.
https://github.com/OpenLineage/OpenLineage

License: Apache Software License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OPENLINEAGE_2_AVAILABLE = False
_OPENLINEAGE_2_IMPORT_ERROR = None
try:
    import openlineage  # type: ignore
    _OPENLINEAGE_2_AVAILABLE = True
    _OPENLINEAGE_2_IMPORT_ERROR = None
except BaseException as exc:
    _OPENLINEAGE_2_AVAILABLE = False
    _OPENLINEAGE_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.openlineage_2")
_ENV_REQUIRED = ()


def is_openlineage_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OPENLINEAGE_2_AVAILABLE


def openlineage_2_memory_add(text: str, namespace: str = "openlineage_2") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenLineage namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openlineage_2_memory_search(query: str, namespace: str = "openlineage_2", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenLineage notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openlineage_2_get_info() -> dict:
    """Return OpenLineage integration info for discovery/registry."""
    info = {
        "name": "OpenLineage",
        "repo": "https://github.com/OpenLineage/OpenLineage",
        "license": "Apache Software License",
        "package": "openlineage-python",
        "available": _OPENLINEAGE_2_AVAILABLE,
        "load_error": _OPENLINEAGE_2_IMPORT_ERROR,
        "capabilities": [
            "is_openlineage_2_available",
            "openlineage_2_memory_add",
            "openlineage_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_openlineage_2_available",
    "openlineage_2_memory_add",
    "openlineage_2_memory_search",
    "openlineage_2_get_info",
]

if _OPENLINEAGE_2_AVAILABLE:
    _logger.info("OpenLineage integration loaded")
else:
    _logger.debug("OpenLineage not available - no-op bridge")
