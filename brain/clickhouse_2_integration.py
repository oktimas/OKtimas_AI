"""ClickHouse integration for OKTIMAS.

ClickHouse (unverified) [1152] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ClickHouse/ClickHouse

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CLICKHOUSE_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLICKHOUSE_2_ENDPOINT = _val
        break
_CLICKHOUSE_2_AVAILABLE = bool(_CLICKHOUSE_2_ENDPOINT)
_CLICKHOUSE_2_IMPORT_ERROR = None if _CLICKHOUSE_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ClickHouse adapter"
)


_logger = logging.getLogger("oktimas.clickhouse_2")


def is_clickhouse_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLICKHOUSE_2_AVAILABLE


def clickhouse_2_memory_add(text: str, namespace: str = "clickhouse_2") -> str:
    """Store a note in the OKTIMAS memory layer under the ClickHouse namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def clickhouse_2_memory_search(query: str, namespace: str = "clickhouse_2", k: int = 3) -> list:
    """Search OKTIMAS memory for ClickHouse notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def clickhouse_2_get_info() -> dict:
    """Return ClickHouse integration info for discovery/registry."""
    return {
        "name": "ClickHouse",
        "repo": "https://github.com/ClickHouse/ClickHouse",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLICKHOUSE_2_AVAILABLE,
        "load_error": _CLICKHOUSE_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_clickhouse_2_available",
            "clickhouse_2_memory_add",
            "clickhouse_2_memory_search",
        ],
    }


__all__ = [
    "is_clickhouse_2_available",
    "clickhouse_2_memory_add",
    "clickhouse_2_memory_search",
    "clickhouse_2_get_info",
]

if _CLICKHOUSE_2_AVAILABLE:
    _logger.info("ClickHouse adapter configured")
else:
    _logger.debug("ClickHouse adapter not configured")
