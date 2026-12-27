"""NornicDB integration for OKTIMAS.

NornicDB (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/orneryd/nornicdb

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NORNICDB_URL',)
_NORNICDB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NORNICDB_ENDPOINT = _val
        break
_NORNICDB_AVAILABLE = bool(_NORNICDB_ENDPOINT)
_NORNICDB_IMPORT_ERROR = None if _NORNICDB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NornicDB adapter"
)


_logger = logging.getLogger("oktimas.nornicdb")


def is_nornicdb_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NORNICDB_AVAILABLE


def nornicdb_memory_add(text: str, namespace: str = "nornicdb") -> str:
    """Store a note in the OKTIMAS memory layer under the NornicDB namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nornicdb_memory_search(query: str, namespace: str = "nornicdb", k: int = 3) -> list:
    """Search OKTIMAS memory for NornicDB notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nornicdb_get_info() -> dict:
    """Return NornicDB integration info for discovery/registry."""
    return {
        "name": "NornicDB",
        "repo": "https://github.com/orneryd/nornicdb",
        "license": "unverified",
        "kind": "adapter",
        "available": _NORNICDB_AVAILABLE,
        "load_error": _NORNICDB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nornicdb_available",
            "nornicdb_memory_add",
            "nornicdb_memory_search",
        ],
    }


__all__ = [
    "is_nornicdb_available",
    "nornicdb_memory_add",
    "nornicdb_memory_search",
    "nornicdb_get_info",
]

if _NORNICDB_AVAILABLE:
    _logger.info("NornicDB adapter configured")
else:
    _logger.debug("NornicDB adapter not configured")
