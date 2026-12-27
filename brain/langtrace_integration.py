"""Langtrace integration for OKTIMAS.

Langtrace (Apache-2.0) [B235] — optional Python package bridge with OKTIMAS memory.
https://github.com/Scale3-Labs/langtrace

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LANGTRACE_AVAILABLE = False
_LANGTRACE_IMPORT_ERROR = None
try:
    import langtrace  # type: ignore
    _LANGTRACE_AVAILABLE = True
    _LANGTRACE_IMPORT_ERROR = None
except Exception as exc:
    _LANGTRACE_AVAILABLE = False
    _LANGTRACE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.langtrace")
_ENV_REQUIRED = ()


def is_langtrace_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LANGTRACE_AVAILABLE


def langtrace_memory_add(text: str, namespace: str = "langtrace") -> str:
    """Store a note in the OKTIMAS memory layer under the Langtrace namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def langtrace_memory_search(query: str, namespace: str = "langtrace", k: int = 3) -> list:
    """Search OKTIMAS memory for Langtrace notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def langtrace_get_info() -> dict:
    """Return Langtrace integration info for discovery/registry."""
    info = {
        "name": "Langtrace",
        "repo": "https://github.com/Scale3-Labs/langtrace",
        "license": "Apache-2.0",
        "package": "langtrace-python-sdk",
        "available": _LANGTRACE_AVAILABLE,
        "load_error": _LANGTRACE_IMPORT_ERROR,
        "capabilities": [
            "is_langtrace_available",
            "langtrace_memory_add",
            "langtrace_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_langtrace_available",
    "langtrace_memory_add",
    "langtrace_memory_search",
    "langtrace_get_info",
]

if _LANGTRACE_AVAILABLE:
    _logger.info("Langtrace integration loaded")
else:
    _logger.debug("Langtrace not available - no-op bridge")
