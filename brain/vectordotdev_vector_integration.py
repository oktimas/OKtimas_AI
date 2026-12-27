"""vector integration for OKTIMAS.

vector (license MPL-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vectordotdev/vector

License: MPL-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VECTORDOTDEV_VECTOR_URL',)
_VECTORDOTDEV_VECTOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VECTORDOTDEV_VECTOR_ENDPOINT = _val
        break
_VECTORDOTDEV_VECTOR_AVAILABLE = bool(_VECTORDOTDEV_VECTOR_ENDPOINT)
_VECTORDOTDEV_VECTOR_IMPORT_ERROR = None if _VECTORDOTDEV_VECTOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the vector adapter"
)


_logger = logging.getLogger("oktimas.vectordotdev_vector")


def is_vectordotdev_vector_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VECTORDOTDEV_VECTOR_AVAILABLE


def vectordotdev_vector_memory_add(text: str, namespace: str = "vectordotdev_vector") -> str:
    """Store a note in the OKTIMAS memory layer under the vector namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vectordotdev_vector_memory_search(query: str, namespace: str = "vectordotdev_vector", k: int = 3) -> list:
    """Search OKTIMAS memory for vector notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vectordotdev_vector_get_info() -> dict:
    """Return vector integration info for discovery/registry."""
    return {
        "name": "vector",
        "repo": "https://github.com/vectordotdev/vector",
        "license": "MPL-2.0",
        "kind": "adapter",
        "available": _VECTORDOTDEV_VECTOR_AVAILABLE,
        "load_error": _VECTORDOTDEV_VECTOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vectordotdev_vector_available",
            "vectordotdev_vector_memory_add",
            "vectordotdev_vector_memory_search",
        ],
    }


__all__ = [
    "is_vectordotdev_vector_available",
    "vectordotdev_vector_memory_add",
    "vectordotdev_vector_memory_search",
    "vectordotdev_vector_get_info",
]

if _VECTORDOTDEV_VECTOR_AVAILABLE:
    _logger.info("vector adapter configured")
else:
    _logger.debug("vector adapter not configured")
