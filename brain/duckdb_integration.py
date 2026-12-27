"""DuckDB integration for OKTIMAS.

In-process analytical SQL database.
https://github.com/duckdb/duckdb

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DUCKDB_AVAILABLE = False
_DUCKDB_IMPORT_ERROR = None
try:
    import duckdb  # type: ignore
    _DUCKDB_AVAILABLE = True
    _DUCKDB_IMPORT_ERROR = None
except Exception as exc:
    _DUCKDB_AVAILABLE = False
    _DUCKDB_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.duckdb")
_ENV_REQUIRED = ()


def is_duckdb_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DUCKDB_AVAILABLE


def duckdb_memory_add(text: str, namespace: str = "duckdb") -> str:
    """Store a note in the OKTIMAS memory layer under the DuckDB namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def duckdb_memory_search(query: str, namespace: str = "duckdb", k: int = 3) -> list:
    """Search OKTIMAS memory for DuckDB notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def duckdb_get_info() -> dict:
    """Return DuckDB integration info for discovery/registry."""
    info = {
        "name": "DuckDB",
        "repo": "https://github.com/duckdb/duckdb",
        "license": "MIT",
        "package": "duckdb",
        "available": _DUCKDB_AVAILABLE,
        "load_error": _DUCKDB_IMPORT_ERROR,
        "capabilities": [
            "is_duckdb_available",
            "duckdb_memory_add",
            "duckdb_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_duckdb_available",
    "duckdb_memory_add",
    "duckdb_memory_search",
    "duckdb_get_info",
]

if _DUCKDB_AVAILABLE:
    _logger.info("DuckDB integration loaded")
else:
    _logger.debug("DuckDB not available - no-op bridge")
