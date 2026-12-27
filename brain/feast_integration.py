"""Feast integration for OKTIMAS.

Feast (Apache-2.0) [B327] — optional Python package bridge with OKTIMAS memory.
https://github.com/feast-dev/feast

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FEAST_AVAILABLE = False
_FEAST_IMPORT_ERROR = None
try:
    import feast  # type: ignore
    _FEAST_AVAILABLE = True
    _FEAST_IMPORT_ERROR = None
except Exception as exc:
    _FEAST_AVAILABLE = False
    _FEAST_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.feast")
_ENV_REQUIRED = ()


def is_feast_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FEAST_AVAILABLE


def feast_memory_add(text: str, namespace: str = "feast") -> str:
    """Store a note in the OKTIMAS memory layer under the Feast namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def feast_memory_search(query: str, namespace: str = "feast", k: int = 3) -> list:
    """Search OKTIMAS memory for Feast notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def feast_get_info() -> dict:
    """Return Feast integration info for discovery/registry."""
    info = {
        "name": "Feast",
        "repo": "https://github.com/feast-dev/feast",
        "license": "Apache-2.0",
        "package": "feast",
        "available": _FEAST_AVAILABLE,
        "load_error": _FEAST_IMPORT_ERROR,
        "capabilities": [
            "is_feast_available",
            "feast_memory_add",
            "feast_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_feast_available",
    "feast_memory_add",
    "feast_memory_search",
    "feast_get_info",
]

if _FEAST_AVAILABLE:
    _logger.info("Feast integration loaded")
else:
    _logger.debug("Feast not available - no-op bridge")
