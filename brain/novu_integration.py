"""Novu integration for OKTIMAS.

Novu (MIT) [725] — optional Python package bridge with OKTIMAS memory.
https://github.com/novuhq/novu

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_NOVU_AVAILABLE = False
_NOVU_IMPORT_ERROR = None
try:
    import novu  # type: ignore
    _NOVU_AVAILABLE = True
    _NOVU_IMPORT_ERROR = None
except BaseException as exc:
    _NOVU_AVAILABLE = False
    _NOVU_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.novu")
_ENV_REQUIRED = ()


def is_novu_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _NOVU_AVAILABLE


def novu_memory_add(text: str, namespace: str = "novu") -> str:
    """Store a note in the OKTIMAS memory layer under the Novu namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def novu_memory_search(query: str, namespace: str = "novu", k: int = 3) -> list:
    """Search OKTIMAS memory for Novu notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def novu_get_info() -> dict:
    """Return Novu integration info for discovery/registry."""
    info = {
        "name": "Novu",
        "repo": "https://github.com/novuhq/novu",
        "license": "MIT",
        "package": "novu",
        "available": _NOVU_AVAILABLE,
        "load_error": _NOVU_IMPORT_ERROR,
        "capabilities": [
            "is_novu_available",
            "novu_memory_add",
            "novu_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_novu_available",
    "novu_memory_add",
    "novu_memory_search",
    "novu_get_info",
]

if _NOVU_AVAILABLE:
    _logger.info("Novu integration loaded")
else:
    _logger.debug("Novu not available - no-op bridge")
