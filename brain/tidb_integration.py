"""TiDB integration for OKTIMAS.

TiDB (Apache-2.0) [B289] — optional Python package bridge with OKTIMAS memory.
https://github.com/pingcap/tidb

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TIDB_AVAILABLE = False
_TIDB_IMPORT_ERROR = None
try:
    import mysql.connector  # type: ignore
    _TIDB_AVAILABLE = True
    _TIDB_IMPORT_ERROR = None
except Exception as exc:
    _TIDB_AVAILABLE = False
    _TIDB_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.tidb")
_ENV_REQUIRED = ('TIDB_URL',)


def is_tidb_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TIDB_AVAILABLE


def tidb_memory_add(text: str, namespace: str = "tidb") -> str:
    """Store a note in the OKTIMAS memory layer under the TiDB namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tidb_memory_search(query: str, namespace: str = "tidb", k: int = 3) -> list:
    """Search OKTIMAS memory for TiDB notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tidb_get_info() -> dict:
    """Return TiDB integration info for discovery/registry."""
    info = {
        "name": "TiDB",
        "repo": "https://github.com/pingcap/tidb",
        "license": "Apache-2.0",
        "package": "mysql-connector-python",
        "available": _TIDB_AVAILABLE,
        "load_error": _TIDB_IMPORT_ERROR,
        "capabilities": [
            "is_tidb_available",
            "tidb_memory_add",
            "tidb_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_tidb_available",
    "tidb_memory_add",
    "tidb_memory_search",
    "tidb_get_info",
]

if _TIDB_AVAILABLE:
    _logger.info("TiDB integration loaded")
else:
    _logger.debug("TiDB not available - no-op bridge")
