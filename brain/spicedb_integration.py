"""spicedb integration for OKTIMAS.

spicedb (unverified) [1601] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/authzed/spicedb

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SPICEDB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SPICEDB_ENDPOINT = _val
        break
_SPICEDB_AVAILABLE = bool(_SPICEDB_ENDPOINT)
_SPICEDB_IMPORT_ERROR = None if _SPICEDB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the spicedb adapter"
)


_logger = logging.getLogger("oktimas.spicedb")


def is_spicedb_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SPICEDB_AVAILABLE


def spicedb_memory_add(text: str, namespace: str = "spicedb") -> str:
    """Store a note in the OKTIMAS memory layer under the spicedb namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def spicedb_memory_search(query: str, namespace: str = "spicedb", k: int = 3) -> list:
    """Search OKTIMAS memory for spicedb notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def spicedb_get_info() -> dict:
    """Return spicedb integration info for discovery/registry."""
    return {
        "name": "spicedb",
        "repo": "https://github.com/authzed/spicedb",
        "license": "unverified",
        "kind": "adapter",
        "available": _SPICEDB_AVAILABLE,
        "load_error": _SPICEDB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_spicedb_available",
            "spicedb_memory_add",
            "spicedb_memory_search",
        ],
    }


__all__ = [
    "is_spicedb_available",
    "spicedb_memory_add",
    "spicedb_memory_search",
    "spicedb_get_info",
]

if _SPICEDB_AVAILABLE:
    _logger.info("spicedb adapter configured")
else:
    _logger.debug("spicedb adapter not configured")
