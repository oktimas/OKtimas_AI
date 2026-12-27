"""Trino integration for OKTIMAS.

Trino (Apache-2.0) [B276] — optional Python package bridge with OKTIMAS memory.
https://github.com/trinodb/trino

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TRINO_AVAILABLE = False
_TRINO_IMPORT_ERROR = None
try:
    import trino  # type: ignore
    _TRINO_AVAILABLE = True
    _TRINO_IMPORT_ERROR = None
except Exception as exc:
    _TRINO_AVAILABLE = False
    _TRINO_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.trino")
_ENV_REQUIRED = ('TRINO_URL',)


def is_trino_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TRINO_AVAILABLE


def trino_memory_add(text: str, namespace: str = "trino") -> str:
    """Store a note in the OKTIMAS memory layer under the Trino namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def trino_memory_search(query: str, namespace: str = "trino", k: int = 3) -> list:
    """Search OKTIMAS memory for Trino notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def trino_get_info() -> dict:
    """Return Trino integration info for discovery/registry."""
    info = {
        "name": "Trino",
        "repo": "https://github.com/trinodb/trino",
        "license": "Apache-2.0",
        "package": "trino",
        "available": _TRINO_AVAILABLE,
        "load_error": _TRINO_IMPORT_ERROR,
        "capabilities": [
            "is_trino_available",
            "trino_memory_add",
            "trino_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_trino_available",
    "trino_memory_add",
    "trino_memory_search",
    "trino_get_info",
]

if _TRINO_AVAILABLE:
    _logger.info("Trino integration loaded")
else:
    _logger.debug("Trino not available - no-op bridge")
