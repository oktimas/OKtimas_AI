"""ArangoDB integration for OKTIMAS.

ArangoDB (BUSL-1.1) [B263] — optional Python package bridge with OKTIMAS memory.
https://github.com/arangodb/arangodb

License: BUSL-1.1. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ARANGODB_AVAILABLE = False
_ARANGODB_IMPORT_ERROR = None
try:
    import arango  # type: ignore
    _ARANGODB_AVAILABLE = True
    _ARANGODB_IMPORT_ERROR = None
except Exception as exc:
    _ARANGODB_AVAILABLE = False
    _ARANGODB_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.arangodb")
_ENV_REQUIRED = ('ARANGO_URL',)


def is_arangodb_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ARANGODB_AVAILABLE


def arangodb_memory_add(text: str, namespace: str = "arangodb") -> str:
    """Store a note in the OKTIMAS memory layer under the ArangoDB namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def arangodb_memory_search(query: str, namespace: str = "arangodb", k: int = 3) -> list:
    """Search OKTIMAS memory for ArangoDB notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def arangodb_get_info() -> dict:
    """Return ArangoDB integration info for discovery/registry."""
    info = {
        "name": "ArangoDB",
        "repo": "https://github.com/arangodb/arangodb",
        "license": "BUSL-1.1",
        "package": "python-arango",
        "available": _ARANGODB_AVAILABLE,
        "load_error": _ARANGODB_IMPORT_ERROR,
        "capabilities": [
            "is_arangodb_available",
            "arangodb_memory_add",
            "arangodb_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_arangodb_available",
    "arangodb_memory_add",
    "arangodb_memory_search",
    "arangodb_get_info",
]

if _ARANGODB_AVAILABLE:
    _logger.info("ArangoDB integration loaded")
else:
    _logger.debug("ArangoDB not available - no-op bridge")
