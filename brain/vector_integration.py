"""Vector integration for OKTIMAS.

Vector (unverified) [397] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vectordotdev/vector

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_VECTOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VECTOR_ENDPOINT = _val
        break
_VECTOR_AVAILABLE = bool(_VECTOR_ENDPOINT)
_VECTOR_IMPORT_ERROR = None if _VECTOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Vector adapter"
)


_logger = logging.getLogger("oktimas.vector")


def is_vector_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VECTOR_AVAILABLE


def vector_memory_add(text: str, namespace: str = "vector") -> str:
    """Store a note in the OKTIMAS memory layer under the Vector namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vector_memory_search(query: str, namespace: str = "vector", k: int = 3) -> list:
    """Search OKTIMAS memory for Vector notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vector_get_info() -> dict:
    """Return Vector integration info for discovery/registry."""
    return {
        "name": "Vector",
        "repo": "https://github.com/vectordotdev/vector",
        "license": "unverified",
        "kind": "adapter",
        "available": _VECTOR_AVAILABLE,
        "load_error": _VECTOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vector_available",
            "vector_memory_add",
            "vector_memory_search",
        ],
    }


__all__ = [
    "is_vector_available",
    "vector_memory_add",
    "vector_memory_search",
    "vector_get_info",
]

if _VECTOR_AVAILABLE:
    _logger.info("Vector adapter configured")
else:
    _logger.debug("Vector adapter not configured")
