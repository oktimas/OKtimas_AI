"""FLORIS integration for OKTIMAS.

FLORIS (Apache-2.0) [320] — optional Python package bridge with OKTIMAS memory.
https://github.com/NREL/floris

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FLORIS_AVAILABLE = False
_FLORIS_IMPORT_ERROR = None
try:
    import floris  # type: ignore
    _FLORIS_AVAILABLE = True
    _FLORIS_IMPORT_ERROR = None
except Exception as exc:
    _FLORIS_AVAILABLE = False
    _FLORIS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.floris")
_ENV_REQUIRED = ()


def is_floris_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FLORIS_AVAILABLE


def floris_memory_add(text: str, namespace: str = "floris") -> str:
    """Store a note in the OKTIMAS memory layer under the FLORIS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def floris_memory_search(query: str, namespace: str = "floris", k: int = 3) -> list:
    """Search OKTIMAS memory for FLORIS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def floris_get_info() -> dict:
    """Return FLORIS integration info for discovery/registry."""
    info = {
        "name": "FLORIS",
        "repo": "https://github.com/NREL/floris",
        "license": "Apache-2.0",
        "package": "floris",
        "available": _FLORIS_AVAILABLE,
        "load_error": _FLORIS_IMPORT_ERROR,
        "capabilities": [
            "is_floris_available",
            "floris_memory_add",
            "floris_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_floris_available",
    "floris_memory_add",
    "floris_memory_search",
    "floris_get_info",
]

if _FLORIS_AVAILABLE:
    _logger.info("FLORIS integration loaded")
else:
    _logger.debug("FLORIS not available - no-op bridge")
