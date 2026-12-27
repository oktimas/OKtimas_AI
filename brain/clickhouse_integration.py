"""ClickHouse integration for OKTIMAS.

ClickHouse (Apache-2.0) [B268] — optional Python package bridge with OKTIMAS memory.
https://github.com/ClickHouse/ClickHouse

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CLICKHOUSE_AVAILABLE = False
_CLICKHOUSE_IMPORT_ERROR = None
try:
    import clickhouse_connect  # type: ignore
    _CLICKHOUSE_AVAILABLE = True
    _CLICKHOUSE_IMPORT_ERROR = None
except Exception as exc:
    _CLICKHOUSE_AVAILABLE = False
    _CLICKHOUSE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.clickhouse")
_ENV_REQUIRED = ('CLICKHOUSE_URL',)


def is_clickhouse_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CLICKHOUSE_AVAILABLE


def clickhouse_memory_add(text: str, namespace: str = "clickhouse") -> str:
    """Store a note in the OKTIMAS memory layer under the ClickHouse namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def clickhouse_memory_search(query: str, namespace: str = "clickhouse", k: int = 3) -> list:
    """Search OKTIMAS memory for ClickHouse notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def clickhouse_get_info() -> dict:
    """Return ClickHouse integration info for discovery/registry."""
    info = {
        "name": "ClickHouse",
        "repo": "https://github.com/ClickHouse/ClickHouse",
        "license": "Apache-2.0",
        "package": "clickhouse-connect",
        "available": _CLICKHOUSE_AVAILABLE,
        "load_error": _CLICKHOUSE_IMPORT_ERROR,
        "capabilities": [
            "is_clickhouse_available",
            "clickhouse_memory_add",
            "clickhouse_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_clickhouse_available",
    "clickhouse_memory_add",
    "clickhouse_memory_search",
    "clickhouse_get_info",
]

if _CLICKHOUSE_AVAILABLE:
    _logger.info("ClickHouse integration loaded")
else:
    _logger.debug("ClickHouse not available - no-op bridge")
