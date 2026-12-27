"""TimescaleDB integration for OKTIMAS.

TimescaleDB (Apache-2.0) [B269] — optional Python package bridge with OKTIMAS memory.
https://github.com/timescale/timescaledb

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TIMESCALEDB_AVAILABLE = False
_TIMESCALEDB_IMPORT_ERROR = None
try:
    import psycopg  # type: ignore
    _TIMESCALEDB_AVAILABLE = True
    _TIMESCALEDB_IMPORT_ERROR = None
except Exception as exc:
    _TIMESCALEDB_AVAILABLE = False
    _TIMESCALEDB_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.timescaledb")
_ENV_REQUIRED = ('TIMESCALE_URL',)


def is_timescaledb_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TIMESCALEDB_AVAILABLE


def timescaledb_memory_add(text: str, namespace: str = "timescaledb") -> str:
    """Store a note in the OKTIMAS memory layer under the TimescaleDB namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def timescaledb_memory_search(query: str, namespace: str = "timescaledb", k: int = 3) -> list:
    """Search OKTIMAS memory for TimescaleDB notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def timescaledb_get_info() -> dict:
    """Return TimescaleDB integration info for discovery/registry."""
    info = {
        "name": "TimescaleDB",
        "repo": "https://github.com/timescale/timescaledb",
        "license": "Apache-2.0",
        "package": "psycopg",
        "available": _TIMESCALEDB_AVAILABLE,
        "load_error": _TIMESCALEDB_IMPORT_ERROR,
        "capabilities": [
            "is_timescaledb_available",
            "timescaledb_memory_add",
            "timescaledb_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_timescaledb_available",
    "timescaledb_memory_add",
    "timescaledb_memory_search",
    "timescaledb_get_info",
]

if _TIMESCALEDB_AVAILABLE:
    _logger.info("TimescaleDB integration loaded")
else:
    _logger.debug("TimescaleDB not available - no-op bridge")
