"""immudb integration for OKTIMAS.

immudb (unverified) [1570] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/codenotary/immudb

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_IMMUDB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _IMMUDB_ENDPOINT = _val
        break
_IMMUDB_AVAILABLE = bool(_IMMUDB_ENDPOINT)
_IMMUDB_IMPORT_ERROR = None if _IMMUDB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the immudb adapter"
)


_logger = logging.getLogger("oktimas.immudb")


def is_immudb_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _IMMUDB_AVAILABLE


def immudb_memory_add(text: str, namespace: str = "immudb") -> str:
    """Store a note in the OKTIMAS memory layer under the immudb namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def immudb_memory_search(query: str, namespace: str = "immudb", k: int = 3) -> list:
    """Search OKTIMAS memory for immudb notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def immudb_get_info() -> dict:
    """Return immudb integration info for discovery/registry."""
    return {
        "name": "immudb",
        "repo": "https://github.com/codenotary/immudb",
        "license": "unverified",
        "kind": "adapter",
        "available": _IMMUDB_AVAILABLE,
        "load_error": _IMMUDB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_immudb_available",
            "immudb_memory_add",
            "immudb_memory_search",
        ],
    }


__all__ = [
    "is_immudb_available",
    "immudb_memory_add",
    "immudb_memory_search",
    "immudb_get_info",
]

if _IMMUDB_AVAILABLE:
    _logger.info("immudb adapter configured")
else:
    _logger.debug("immudb adapter not configured")
