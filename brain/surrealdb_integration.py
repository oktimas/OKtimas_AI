"""SurrealDB integration for OKTIMAS.

SurrealDB (Apache-2.0) [B265] — optional Python package bridge with OKTIMAS memory.
https://github.com/surrealdb/surrealdb

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SURREALDB_AVAILABLE = False
_SURREALDB_IMPORT_ERROR = None
try:
    import surrealdb  # type: ignore
    _SURREALDB_AVAILABLE = True
    _SURREALDB_IMPORT_ERROR = None
except Exception as exc:
    _SURREALDB_AVAILABLE = False
    _SURREALDB_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.surrealdb")
_ENV_REQUIRED = ('SURREAL_URL',)


def is_surrealdb_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SURREALDB_AVAILABLE


def surrealdb_memory_add(text: str, namespace: str = "surrealdb") -> str:
    """Store a note in the OKTIMAS memory layer under the SurrealDB namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def surrealdb_memory_search(query: str, namespace: str = "surrealdb", k: int = 3) -> list:
    """Search OKTIMAS memory for SurrealDB notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def surrealdb_get_info() -> dict:
    """Return SurrealDB integration info for discovery/registry."""
    info = {
        "name": "SurrealDB",
        "repo": "https://github.com/surrealdb/surrealdb",
        "license": "Apache-2.0",
        "package": "surrealdb",
        "available": _SURREALDB_AVAILABLE,
        "load_error": _SURREALDB_IMPORT_ERROR,
        "capabilities": [
            "is_surrealdb_available",
            "surrealdb_memory_add",
            "surrealdb_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_surrealdb_available",
    "surrealdb_memory_add",
    "surrealdb_memory_search",
    "surrealdb_get_info",
]

if _SURREALDB_AVAILABLE:
    _logger.info("SurrealDB integration loaded")
else:
    _logger.debug("SurrealDB not available - no-op bridge")
