"""DIN-SQL integration for OKTIMAS.

DIN-SQL (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mohammadrezapourreza/few-shot-nl2sql-with-prompting

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DIN_SQL_URL',)
_DIN_SQL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DIN_SQL_ENDPOINT = _val
        break
_DIN_SQL_AVAILABLE = bool(_DIN_SQL_ENDPOINT)
_DIN_SQL_IMPORT_ERROR = None if _DIN_SQL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DIN-SQL adapter"
)


_logger = logging.getLogger("oktimas.din_sql")


def is_din_sql_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DIN_SQL_AVAILABLE


def din_sql_memory_add(text: str, namespace: str = "din_sql") -> str:
    """Store a note in the OKTIMAS memory layer under the DIN-SQL namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def din_sql_memory_search(query: str, namespace: str = "din_sql", k: int = 3) -> list:
    """Search OKTIMAS memory for DIN-SQL notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def din_sql_get_info() -> dict:
    """Return DIN-SQL integration info for discovery/registry."""
    return {
        "name": "DIN-SQL",
        "repo": "https://github.com/mohammadrezapourreza/few-shot-nl2sql-with-prompting",
        "license": "unverified",
        "kind": "adapter",
        "available": _DIN_SQL_AVAILABLE,
        "load_error": _DIN_SQL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_din_sql_available",
            "din_sql_memory_add",
            "din_sql_memory_search",
        ],
    }


__all__ = [
    "is_din_sql_available",
    "din_sql_memory_add",
    "din_sql_memory_search",
    "din_sql_get_info",
]

if _DIN_SQL_AVAILABLE:
    _logger.info("DIN-SQL adapter configured")
else:
    _logger.debug("DIN-SQL adapter not configured")
