"""dbx integration for OKTIMAS.

dbx (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/t8y2/dbx

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DBX_URL',)
_DBX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DBX_ENDPOINT = _val
        break
_DBX_AVAILABLE = bool(_DBX_ENDPOINT)
_DBX_IMPORT_ERROR = None if _DBX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dbx adapter"
)


_logger = logging.getLogger("oktimas.dbx")


def is_dbx_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DBX_AVAILABLE


def dbx_memory_add(text: str, namespace: str = "dbx") -> str:
    """Store a note in the OKTIMAS memory layer under the dbx namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dbx_memory_search(query: str, namespace: str = "dbx", k: int = 3) -> list:
    """Search OKTIMAS memory for dbx notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dbx_get_info() -> dict:
    """Return dbx integration info for discovery/registry."""
    return {
        "name": "dbx",
        "repo": "https://github.com/t8y2/dbx",
        "license": "unverified",
        "kind": "adapter",
        "available": _DBX_AVAILABLE,
        "load_error": _DBX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dbx_available",
            "dbx_memory_add",
            "dbx_memory_search",
        ],
    }


__all__ = [
    "is_dbx_available",
    "dbx_memory_add",
    "dbx_memory_search",
    "dbx_get_info",
]

if _DBX_AVAILABLE:
    _logger.info("dbx adapter configured")
else:
    _logger.debug("dbx adapter not configured")
