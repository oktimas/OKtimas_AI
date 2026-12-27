"""YugabyteDB integration for OKTIMAS.

YugabyteDB (unverified) [459] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/yugabyte/yugabyte-db

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('YUGABYTEDB_URL',)
_YUGABYTEDB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _YUGABYTEDB_ENDPOINT = _val
        break
_YUGABYTEDB_AVAILABLE = bool(_YUGABYTEDB_ENDPOINT)
_YUGABYTEDB_IMPORT_ERROR = None if _YUGABYTEDB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the YugabyteDB adapter"
)


_logger = logging.getLogger("oktimas.yugabytedb")


def is_yugabytedb_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _YUGABYTEDB_AVAILABLE


def yugabytedb_memory_add(text: str, namespace: str = "yugabytedb") -> str:
    """Store a note in the OKTIMAS memory layer under the YugabyteDB namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def yugabytedb_memory_search(query: str, namespace: str = "yugabytedb", k: int = 3) -> list:
    """Search OKTIMAS memory for YugabyteDB notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def yugabytedb_get_info() -> dict:
    """Return YugabyteDB integration info for discovery/registry."""
    return {
        "name": "YugabyteDB",
        "repo": "https://github.com/yugabyte/yugabyte-db",
        "license": "unverified",
        "kind": "adapter",
        "available": _YUGABYTEDB_AVAILABLE,
        "load_error": _YUGABYTEDB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_yugabytedb_available",
            "yugabytedb_memory_add",
            "yugabytedb_memory_search",
        ],
    }


__all__ = [
    "is_yugabytedb_available",
    "yugabytedb_memory_add",
    "yugabytedb_memory_search",
    "yugabytedb_get_info",
]

if _YUGABYTEDB_AVAILABLE:
    _logger.info("YugabyteDB adapter configured")
else:
    _logger.debug("YugabyteDB adapter not configured")
