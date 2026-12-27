"""SimpleITK integration for OKTIMAS.

SimpleITK (Apache-2.0) [939] — optional Python package bridge with OKTIMAS memory.
https://github.com/SimpleITK/SimpleITK

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SIMPLEITK_AVAILABLE = False
_SIMPLEITK_IMPORT_ERROR = None
try:
    import SimpleITK  # type: ignore
    _SIMPLEITK_AVAILABLE = True
    _SIMPLEITK_IMPORT_ERROR = None
except BaseException as exc:
    _SIMPLEITK_AVAILABLE = False
    _SIMPLEITK_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.simpleitk")
_ENV_REQUIRED = ()


def is_simpleitk_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SIMPLEITK_AVAILABLE


def simpleitk_memory_add(text: str, namespace: str = "simpleitk") -> str:
    """Store a note in the OKTIMAS memory layer under the SimpleITK namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def simpleitk_memory_search(query: str, namespace: str = "simpleitk", k: int = 3) -> list:
    """Search OKTIMAS memory for SimpleITK notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def simpleitk_get_info() -> dict:
    """Return SimpleITK integration info for discovery/registry."""
    info = {
        "name": "SimpleITK",
        "repo": "https://github.com/SimpleITK/SimpleITK",
        "license": "Apache-2.0",
        "package": "SimpleITK",
        "available": _SIMPLEITK_AVAILABLE,
        "load_error": _SIMPLEITK_IMPORT_ERROR,
        "capabilities": [
            "is_simpleitk_available",
            "simpleitk_memory_add",
            "simpleitk_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_simpleitk_available",
    "simpleitk_memory_add",
    "simpleitk_memory_search",
    "simpleitk_get_info",
]

if _SIMPLEITK_AVAILABLE:
    _logger.info("SimpleITK integration loaded")
else:
    _logger.debug("SimpleITK not available - no-op bridge")
