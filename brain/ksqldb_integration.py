"""ksqlDB integration for OKTIMAS.

ksqlDB (unverified) [424] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/confluentinc/ksql

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KSQLDB_URL',)
_KSQLDB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KSQLDB_ENDPOINT = _val
        break
_KSQLDB_AVAILABLE = bool(_KSQLDB_ENDPOINT)
_KSQLDB_IMPORT_ERROR = None if _KSQLDB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ksqlDB adapter"
)


_logger = logging.getLogger("oktimas.ksqldb")


def is_ksqldb_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KSQLDB_AVAILABLE


def ksqldb_memory_add(text: str, namespace: str = "ksqldb") -> str:
    """Store a note in the OKTIMAS memory layer under the ksqlDB namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ksqldb_memory_search(query: str, namespace: str = "ksqldb", k: int = 3) -> list:
    """Search OKTIMAS memory for ksqlDB notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ksqldb_get_info() -> dict:
    """Return ksqlDB integration info for discovery/registry."""
    return {
        "name": "ksqlDB",
        "repo": "https://github.com/confluentinc/ksql",
        "license": "unverified",
        "kind": "adapter",
        "available": _KSQLDB_AVAILABLE,
        "load_error": _KSQLDB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ksqldb_available",
            "ksqldb_memory_add",
            "ksqldb_memory_search",
        ],
    }


__all__ = [
    "is_ksqldb_available",
    "ksqldb_memory_add",
    "ksqldb_memory_search",
    "ksqldb_get_info",
]

if _KSQLDB_AVAILABLE:
    _logger.info("ksqlDB adapter configured")
else:
    _logger.debug("ksqlDB adapter not configured")
