"""libMesh/libmesh integration for OKTIMAS.

libMesh/libmesh (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/libMesh/libmesh

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIBMESH_LIBMESH_URL',)
_LIBMESH_LIBMESH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIBMESH_LIBMESH_ENDPOINT = _val
        break
_LIBMESH_LIBMESH_AVAILABLE = bool(_LIBMESH_LIBMESH_ENDPOINT)
_LIBMESH_LIBMESH_IMPORT_ERROR = None if _LIBMESH_LIBMESH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the libMesh/libmesh adapter"
)


_logger = logging.getLogger("oktimas.libmesh_libmesh")


def is_libmesh_libmesh_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIBMESH_LIBMESH_AVAILABLE


def libmesh_libmesh_memory_add(text: str, namespace: str = "libmesh_libmesh") -> str:
    """Store a note in the OKTIMAS memory layer under the libMesh/libmesh namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def libmesh_libmesh_memory_search(query: str, namespace: str = "libmesh_libmesh", k: int = 3) -> list:
    """Search OKTIMAS memory for libMesh/libmesh notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def libmesh_libmesh_get_info() -> dict:
    """Return libMesh/libmesh integration info for discovery/registry."""
    return {
        "name": "libMesh/libmesh",
        "repo": "https://github.com/libMesh/libmesh",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIBMESH_LIBMESH_AVAILABLE,
        "load_error": _LIBMESH_LIBMESH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_libmesh_libmesh_available",
            "libmesh_libmesh_memory_add",
            "libmesh_libmesh_memory_search",
        ],
    }


__all__ = [
    "is_libmesh_libmesh_available",
    "libmesh_libmesh_memory_add",
    "libmesh_libmesh_memory_search",
    "libmesh_libmesh_get_info",
]

if _LIBMESH_LIBMESH_AVAILABLE:
    _logger.info("libMesh/libmesh adapter configured")
else:
    _logger.debug("libMesh/libmesh adapter not configured")
