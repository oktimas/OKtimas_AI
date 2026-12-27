"""FalkorDB integration for OKTIMAS.

FalkorDB (MIT License) [36] — optional Python package bridge with OKTIMAS memory.
https://github.com/FalkorDB/FalkorDB

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FALKORDB_AVAILABLE = False
_FALKORDB_IMPORT_ERROR = None
try:
    import falkordb  # type: ignore
    _FALKORDB_AVAILABLE = True
    _FALKORDB_IMPORT_ERROR = None
except BaseException as exc:
    _FALKORDB_AVAILABLE = False
    _FALKORDB_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.falkordb")
_ENV_REQUIRED = ('FALKORDB_URL',)


def is_falkordb_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FALKORDB_AVAILABLE


def falkordb_memory_add(text: str, namespace: str = "falkordb") -> str:
    """Store a note in the OKTIMAS memory layer under the FalkorDB namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def falkordb_memory_search(query: str, namespace: str = "falkordb", k: int = 3) -> list:
    """Search OKTIMAS memory for FalkorDB notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def falkordb_get_info() -> dict:
    """Return FalkorDB integration info for discovery/registry."""
    info = {
        "name": "FalkorDB",
        "repo": "https://github.com/FalkorDB/FalkorDB",
        "license": "MIT License",
        "package": "FalkorDB",
        "available": _FALKORDB_AVAILABLE,
        "load_error": _FALKORDB_IMPORT_ERROR,
        "capabilities": [
            "is_falkordb_available",
            "falkordb_memory_add",
            "falkordb_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_falkordb_available",
    "falkordb_memory_add",
    "falkordb_memory_search",
    "falkordb_get_info",
]

if _FALKORDB_AVAILABLE:
    _logger.info("FalkorDB integration loaded")
else:
    _logger.debug("FalkorDB not available - no-op bridge")
