"""Vigil integration for OKTIMAS.

Vigil (Apache-2.0) [B220] — optional Python package bridge with OKTIMAS memory.
https://github.com/deadbits/vigil-llm

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_VIGIL_AVAILABLE = False
_VIGIL_IMPORT_ERROR = None
try:
    import vigil  # type: ignore
    _VIGIL_AVAILABLE = True
    _VIGIL_IMPORT_ERROR = None
except Exception as exc:
    _VIGIL_AVAILABLE = False
    _VIGIL_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.vigil")
_ENV_REQUIRED = ()


def is_vigil_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _VIGIL_AVAILABLE


def vigil_memory_add(text: str, namespace: str = "vigil") -> str:
    """Store a note in the OKTIMAS memory layer under the Vigil namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vigil_memory_search(query: str, namespace: str = "vigil", k: int = 3) -> list:
    """Search OKTIMAS memory for Vigil notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vigil_get_info() -> dict:
    """Return Vigil integration info for discovery/registry."""
    info = {
        "name": "Vigil",
        "repo": "https://github.com/deadbits/vigil-llm",
        "license": "Apache-2.0",
        "package": "vigil-llm",
        "available": _VIGIL_AVAILABLE,
        "load_error": _VIGIL_IMPORT_ERROR,
        "capabilities": [
            "is_vigil_available",
            "vigil_memory_add",
            "vigil_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_vigil_available",
    "vigil_memory_add",
    "vigil_memory_search",
    "vigil_get_info",
]

if _VIGIL_AVAILABLE:
    _logger.info("Vigil integration loaded")
else:
    _logger.debug("Vigil not available - no-op bridge")
