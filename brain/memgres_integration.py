"""memgres integration for OKTIMAS.

memgres (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lhgravendeel/memgres

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MEMGRES_URL',)
_MEMGRES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MEMGRES_ENDPOINT = _val
        break
_MEMGRES_AVAILABLE = bool(_MEMGRES_ENDPOINT)
_MEMGRES_IMPORT_ERROR = None if _MEMGRES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the memgres adapter"
)


_logger = logging.getLogger("oktimas.memgres")


def is_memgres_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MEMGRES_AVAILABLE


def memgres_memory_add(text: str, namespace: str = "memgres") -> str:
    """Store a note in the OKTIMAS memory layer under the memgres namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def memgres_memory_search(query: str, namespace: str = "memgres", k: int = 3) -> list:
    """Search OKTIMAS memory for memgres notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def memgres_get_info() -> dict:
    """Return memgres integration info for discovery/registry."""
    return {
        "name": "memgres",
        "repo": "https://github.com/lhgravendeel/memgres",
        "license": "unverified",
        "kind": "adapter",
        "available": _MEMGRES_AVAILABLE,
        "load_error": _MEMGRES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_memgres_available",
            "memgres_memory_add",
            "memgres_memory_search",
        ],
    }


__all__ = [
    "is_memgres_available",
    "memgres_memory_add",
    "memgres_memory_search",
    "memgres_get_info",
]

if _MEMGRES_AVAILABLE:
    _logger.info("memgres adapter configured")
else:
    _logger.debug("memgres adapter not configured")
