"""HelixDB integration for OKTIMAS.

HelixDB (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/helixdb/helix-db

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HELIXDB_URL',)
_HELIXDB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HELIXDB_ENDPOINT = _val
        break
_HELIXDB_AVAILABLE = bool(_HELIXDB_ENDPOINT)
_HELIXDB_IMPORT_ERROR = None if _HELIXDB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the HelixDB adapter"
)


_logger = logging.getLogger("oktimas.helixdb")


def is_helixdb_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HELIXDB_AVAILABLE


def helixdb_memory_add(text: str, namespace: str = "helixdb") -> str:
    """Store a note in the OKTIMAS memory layer under the HelixDB namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def helixdb_memory_search(query: str, namespace: str = "helixdb", k: int = 3) -> list:
    """Search OKTIMAS memory for HelixDB notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def helixdb_get_info() -> dict:
    """Return HelixDB integration info for discovery/registry."""
    return {
        "name": "HelixDB",
        "repo": "https://github.com/helixdb/helix-db",
        "license": "unverified",
        "kind": "adapter",
        "available": _HELIXDB_AVAILABLE,
        "load_error": _HELIXDB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_helixdb_available",
            "helixdb_memory_add",
            "helixdb_memory_search",
        ],
    }


__all__ = [
    "is_helixdb_available",
    "helixdb_memory_add",
    "helixdb_memory_search",
    "helixdb_get_info",
]

if _HELIXDB_AVAILABLE:
    _logger.info("HelixDB adapter configured")
else:
    _logger.debug("HelixDB adapter not configured")
