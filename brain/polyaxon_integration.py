"""polyaxon integration for OKTIMAS.

polyaxon (Apache-2.0) [94] — optional Python package bridge with OKTIMAS memory.
https://github.com/polyaxon/polyaxon

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_POLYAXON_AVAILABLE = False
_POLYAXON_IMPORT_ERROR = None
try:
    import polyaxon  # type: ignore
    _POLYAXON_AVAILABLE = True
    _POLYAXON_IMPORT_ERROR = None
except BaseException as exc:
    _POLYAXON_AVAILABLE = False
    _POLYAXON_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.polyaxon")
_ENV_REQUIRED = ('POLYAXON_URL',)


def is_polyaxon_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _POLYAXON_AVAILABLE


def polyaxon_memory_add(text: str, namespace: str = "polyaxon") -> str:
    """Store a note in the OKTIMAS memory layer under the polyaxon namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def polyaxon_memory_search(query: str, namespace: str = "polyaxon", k: int = 3) -> list:
    """Search OKTIMAS memory for polyaxon notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def polyaxon_get_info() -> dict:
    """Return polyaxon integration info for discovery/registry."""
    info = {
        "name": "polyaxon",
        "repo": "https://github.com/polyaxon/polyaxon",
        "license": "Apache-2.0",
        "package": "polyaxon",
        "available": _POLYAXON_AVAILABLE,
        "load_error": _POLYAXON_IMPORT_ERROR,
        "capabilities": [
            "is_polyaxon_available",
            "polyaxon_memory_add",
            "polyaxon_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_polyaxon_available",
    "polyaxon_memory_add",
    "polyaxon_memory_search",
    "polyaxon_get_info",
]

if _POLYAXON_AVAILABLE:
    _logger.info("polyaxon integration loaded")
else:
    _logger.debug("polyaxon not available - no-op bridge")
