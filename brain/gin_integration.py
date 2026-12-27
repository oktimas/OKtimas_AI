"""Gin integration for OKTIMAS.

Gin (unverified) [513] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gin-gonic/gin

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_GIN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GIN_ENDPOINT = _val
        break
_GIN_AVAILABLE = bool(_GIN_ENDPOINT)
_GIN_IMPORT_ERROR = None if _GIN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Gin adapter"
)


_logger = logging.getLogger("oktimas.gin")


def is_gin_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GIN_AVAILABLE


def gin_memory_add(text: str, namespace: str = "gin") -> str:
    """Store a note in the OKTIMAS memory layer under the Gin namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gin_memory_search(query: str, namespace: str = "gin", k: int = 3) -> list:
    """Search OKTIMAS memory for Gin notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gin_get_info() -> dict:
    """Return Gin integration info for discovery/registry."""
    return {
        "name": "Gin",
        "repo": "https://github.com/gin-gonic/gin",
        "license": "unverified",
        "kind": "adapter",
        "available": _GIN_AVAILABLE,
        "load_error": _GIN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gin_available",
            "gin_memory_add",
            "gin_memory_search",
        ],
    }


__all__ = [
    "is_gin_available",
    "gin_memory_add",
    "gin_memory_search",
    "gin_get_info",
]

if _GIN_AVAILABLE:
    _logger.info("Gin adapter configured")
else:
    _logger.debug("Gin adapter not configured")
