"""CadQuery integration for OKTIMAS.

CadQuery (Apache Public License 2.0) [878] — optional Python package bridge with OKTIMAS memory.
https://github.com/CadQuery/cadquery

License: Apache Public License 2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CADQUERY_AVAILABLE = False
_CADQUERY_IMPORT_ERROR = None
try:
    import cadquery  # type: ignore
    _CADQUERY_AVAILABLE = True
    _CADQUERY_IMPORT_ERROR = None
except BaseException as exc:
    _CADQUERY_AVAILABLE = False
    _CADQUERY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.cadquery")
_ENV_REQUIRED = ()


def is_cadquery_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CADQUERY_AVAILABLE


def cadquery_memory_add(text: str, namespace: str = "cadquery") -> str:
    """Store a note in the OKTIMAS memory layer under the CadQuery namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cadquery_memory_search(query: str, namespace: str = "cadquery", k: int = 3) -> list:
    """Search OKTIMAS memory for CadQuery notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cadquery_get_info() -> dict:
    """Return CadQuery integration info for discovery/registry."""
    info = {
        "name": "CadQuery",
        "repo": "https://github.com/CadQuery/cadquery",
        "license": "Apache Public License 2.0",
        "package": "cadquery",
        "available": _CADQUERY_AVAILABLE,
        "load_error": _CADQUERY_IMPORT_ERROR,
        "capabilities": [
            "is_cadquery_available",
            "cadquery_memory_add",
            "cadquery_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_cadquery_available",
    "cadquery_memory_add",
    "cadquery_memory_search",
    "cadquery_get_info",
]

if _CADQUERY_AVAILABLE:
    _logger.info("CadQuery integration loaded")
else:
    _logger.debug("CadQuery not available - no-op bridge")
