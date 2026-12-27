"""libSQL integration for OKTIMAS.

libSQL (unverified) [452] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tursodatabase/libsql

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIBSQL_URL',)
_LIBSQL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIBSQL_ENDPOINT = _val
        break
_LIBSQL_AVAILABLE = bool(_LIBSQL_ENDPOINT)
_LIBSQL_IMPORT_ERROR = None if _LIBSQL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the libSQL adapter"
)


_logger = logging.getLogger("oktimas.libsql")


def is_libsql_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIBSQL_AVAILABLE


def libsql_memory_add(text: str, namespace: str = "libsql") -> str:
    """Store a note in the OKTIMAS memory layer under the libSQL namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def libsql_memory_search(query: str, namespace: str = "libsql", k: int = 3) -> list:
    """Search OKTIMAS memory for libSQL notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def libsql_get_info() -> dict:
    """Return libSQL integration info for discovery/registry."""
    return {
        "name": "libSQL",
        "repo": "https://github.com/tursodatabase/libsql",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIBSQL_AVAILABLE,
        "load_error": _LIBSQL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_libsql_available",
            "libsql_memory_add",
            "libsql_memory_search",
        ],
    }


__all__ = [
    "is_libsql_available",
    "libsql_memory_add",
    "libsql_memory_search",
    "libsql_get_info",
]

if _LIBSQL_AVAILABLE:
    _logger.info("libSQL adapter configured")
else:
    _logger.debug("libSQL adapter not configured")
