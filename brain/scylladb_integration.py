"""ScyllaDB integration for OKTIMAS.

ScyllaDB (unverified) [458] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/scylladb/scylladb

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SCYLLADB_URL',)
_SCYLLADB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SCYLLADB_ENDPOINT = _val
        break
_SCYLLADB_AVAILABLE = bool(_SCYLLADB_ENDPOINT)
_SCYLLADB_IMPORT_ERROR = None if _SCYLLADB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ScyllaDB adapter"
)


_logger = logging.getLogger("oktimas.scylladb")


def is_scylladb_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SCYLLADB_AVAILABLE


def scylladb_memory_add(text: str, namespace: str = "scylladb") -> str:
    """Store a note in the OKTIMAS memory layer under the ScyllaDB namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def scylladb_memory_search(query: str, namespace: str = "scylladb", k: int = 3) -> list:
    """Search OKTIMAS memory for ScyllaDB notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def scylladb_get_info() -> dict:
    """Return ScyllaDB integration info for discovery/registry."""
    return {
        "name": "ScyllaDB",
        "repo": "https://github.com/scylladb/scylladb",
        "license": "unverified",
        "kind": "adapter",
        "available": _SCYLLADB_AVAILABLE,
        "load_error": _SCYLLADB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_scylladb_available",
            "scylladb_memory_add",
            "scylladb_memory_search",
        ],
    }


__all__ = [
    "is_scylladb_available",
    "scylladb_memory_add",
    "scylladb_memory_search",
    "scylladb_get_info",
]

if _SCYLLADB_AVAILABLE:
    _logger.info("ScyllaDB adapter configured")
else:
    _logger.debug("ScyllaDB adapter not configured")
