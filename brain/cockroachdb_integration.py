"""CockroachDB integration for OKTIMAS.

CockroachDB (BUSL-1.1) [B288] — optional Python package bridge with OKTIMAS memory.
https://github.com/cockroachdb/cockroach

License: BUSL-1.1. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_COCKROACHDB_AVAILABLE = False
_COCKROACHDB_IMPORT_ERROR = None
try:
    import psycopg  # type: ignore
    _COCKROACHDB_AVAILABLE = True
    _COCKROACHDB_IMPORT_ERROR = None
except Exception as exc:
    _COCKROACHDB_AVAILABLE = False
    _COCKROACHDB_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.cockroachdb")
_ENV_REQUIRED = ('COCKROACH_URL',)


def is_cockroachdb_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _COCKROACHDB_AVAILABLE


def cockroachdb_memory_add(text: str, namespace: str = "cockroachdb") -> str:
    """Store a note in the OKTIMAS memory layer under the CockroachDB namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cockroachdb_memory_search(query: str, namespace: str = "cockroachdb", k: int = 3) -> list:
    """Search OKTIMAS memory for CockroachDB notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cockroachdb_get_info() -> dict:
    """Return CockroachDB integration info for discovery/registry."""
    info = {
        "name": "CockroachDB",
        "repo": "https://github.com/cockroachdb/cockroach",
        "license": "BUSL-1.1",
        "package": "psycopg",
        "available": _COCKROACHDB_AVAILABLE,
        "load_error": _COCKROACHDB_IMPORT_ERROR,
        "capabilities": [
            "is_cockroachdb_available",
            "cockroachdb_memory_add",
            "cockroachdb_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_cockroachdb_available",
    "cockroachdb_memory_add",
    "cockroachdb_memory_search",
    "cockroachdb_get_info",
]

if _COCKROACHDB_AVAILABLE:
    _logger.info("CockroachDB integration loaded")
else:
    _logger.debug("CockroachDB not available - no-op bridge")
