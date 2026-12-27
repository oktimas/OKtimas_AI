"""DAIL-SQL integration for OKTIMAS.

DAIL-SQL (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/beachwang/dail-sql

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DAIL_SQL_URL',)
_DAIL_SQL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DAIL_SQL_ENDPOINT = _val
        break
_DAIL_SQL_AVAILABLE = bool(_DAIL_SQL_ENDPOINT)
_DAIL_SQL_IMPORT_ERROR = None if _DAIL_SQL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DAIL-SQL adapter"
)


_logger = logging.getLogger("oktimas.dail_sql")


def is_dail_sql_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DAIL_SQL_AVAILABLE


def dail_sql_memory_add(text: str, namespace: str = "dail_sql") -> str:
    """Store a note in the OKTIMAS memory layer under the DAIL-SQL namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dail_sql_memory_search(query: str, namespace: str = "dail_sql", k: int = 3) -> list:
    """Search OKTIMAS memory for DAIL-SQL notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dail_sql_get_info() -> dict:
    """Return DAIL-SQL integration info for discovery/registry."""
    return {
        "name": "DAIL-SQL",
        "repo": "https://github.com/beachwang/dail-sql",
        "license": "unverified",
        "kind": "adapter",
        "available": _DAIL_SQL_AVAILABLE,
        "load_error": _DAIL_SQL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dail_sql_available",
            "dail_sql_memory_add",
            "dail_sql_memory_search",
        ],
    }


__all__ = [
    "is_dail_sql_available",
    "dail_sql_memory_add",
    "dail_sql_memory_search",
    "dail_sql_get_info",
]

if _DAIL_SQL_AVAILABLE:
    _logger.info("DAIL-SQL adapter configured")
else:
    _logger.debug("DAIL-SQL adapter not configured")
