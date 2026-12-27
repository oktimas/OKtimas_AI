"""Instrukt integration for OKTIMAS.

Instrukt (AGPL-3.0) [11] — optional Python package bridge with OKTIMAS memory.
https://github.com/blob42/Instrukt

License: AGPL-3.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_INSTRUKT_AVAILABLE = False
_INSTRUKT_IMPORT_ERROR = None
try:
    import instrukt  # type: ignore
    _INSTRUKT_AVAILABLE = True
    _INSTRUKT_IMPORT_ERROR = None
except BaseException as exc:
    _INSTRUKT_AVAILABLE = False
    _INSTRUKT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.instrukt")
_ENV_REQUIRED = ('INSTRUKT_URL',)


def is_instrukt_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _INSTRUKT_AVAILABLE


def instrukt_memory_add(text: str, namespace: str = "instrukt") -> str:
    """Store a note in the OKTIMAS memory layer under the Instrukt namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def instrukt_memory_search(query: str, namespace: str = "instrukt", k: int = 3) -> list:
    """Search OKTIMAS memory for Instrukt notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def instrukt_get_info() -> dict:
    """Return Instrukt integration info for discovery/registry."""
    info = {
        "name": "Instrukt",
        "repo": "https://github.com/blob42/Instrukt",
        "license": "AGPL-3.0",
        "package": "instrukt",
        "available": _INSTRUKT_AVAILABLE,
        "load_error": _INSTRUKT_IMPORT_ERROR,
        "capabilities": [
            "is_instrukt_available",
            "instrukt_memory_add",
            "instrukt_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_instrukt_available",
    "instrukt_memory_add",
    "instrukt_memory_search",
    "instrukt_get_info",
]

if _INSTRUKT_AVAILABLE:
    _logger.info("Instrukt integration loaded")
else:
    _logger.debug("Instrukt not available - no-op bridge")
