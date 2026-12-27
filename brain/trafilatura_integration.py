"""trafilatura integration for OKTIMAS.

trafilatura (Apache-2.0) [B88] — optional Python package bridge with OKTIMAS memory.
https://github.com/adbar/trafilatura

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TRAFILATURA_AVAILABLE = False
_TRAFILATURA_IMPORT_ERROR = None
try:
    import trafilatura  # type: ignore
    _TRAFILATURA_AVAILABLE = True
    _TRAFILATURA_IMPORT_ERROR = None
except Exception as exc:
    _TRAFILATURA_AVAILABLE = False
    _TRAFILATURA_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.trafilatura")
_ENV_REQUIRED = ()


def is_trafilatura_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TRAFILATURA_AVAILABLE


def trafilatura_memory_add(text: str, namespace: str = "trafilatura") -> str:
    """Store a note in the OKTIMAS memory layer under the trafilatura namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def trafilatura_memory_search(query: str, namespace: str = "trafilatura", k: int = 3) -> list:
    """Search OKTIMAS memory for trafilatura notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def trafilatura_get_info() -> dict:
    """Return trafilatura integration info for discovery/registry."""
    info = {
        "name": "trafilatura",
        "repo": "https://github.com/adbar/trafilatura",
        "license": "Apache-2.0",
        "package": "trafilatura",
        "available": _TRAFILATURA_AVAILABLE,
        "load_error": _TRAFILATURA_IMPORT_ERROR,
        "capabilities": [
            "is_trafilatura_available",
            "trafilatura_memory_add",
            "trafilatura_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_trafilatura_available",
    "trafilatura_memory_add",
    "trafilatura_memory_search",
    "trafilatura_get_info",
]

if _TRAFILATURA_AVAILABLE:
    _logger.info("trafilatura integration loaded")
else:
    _logger.debug("trafilatura not available - no-op bridge")
