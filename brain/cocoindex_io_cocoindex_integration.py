"""cocoindex integration for OKTIMAS.

cocoindex (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cocoindex-io/cocoindex

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COCOINDEX_IO_COCOINDEX_URL',)
_COCOINDEX_IO_COCOINDEX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COCOINDEX_IO_COCOINDEX_ENDPOINT = _val
        break
_COCOINDEX_IO_COCOINDEX_AVAILABLE = bool(_COCOINDEX_IO_COCOINDEX_ENDPOINT)
_COCOINDEX_IO_COCOINDEX_IMPORT_ERROR = None if _COCOINDEX_IO_COCOINDEX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cocoindex adapter"
)


_logger = logging.getLogger("oktimas.cocoindex_io_cocoindex")


def is_cocoindex_io_cocoindex_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COCOINDEX_IO_COCOINDEX_AVAILABLE


def cocoindex_io_cocoindex_memory_add(text: str, namespace: str = "cocoindex_io_cocoindex") -> str:
    """Store a note in the OKTIMAS memory layer under the cocoindex namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cocoindex_io_cocoindex_memory_search(query: str, namespace: str = "cocoindex_io_cocoindex", k: int = 3) -> list:
    """Search OKTIMAS memory for cocoindex notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cocoindex_io_cocoindex_get_info() -> dict:
    """Return cocoindex integration info for discovery/registry."""
    return {
        "name": "cocoindex",
        "repo": "https://github.com/cocoindex-io/cocoindex",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _COCOINDEX_IO_COCOINDEX_AVAILABLE,
        "load_error": _COCOINDEX_IO_COCOINDEX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cocoindex_io_cocoindex_available",
            "cocoindex_io_cocoindex_memory_add",
            "cocoindex_io_cocoindex_memory_search",
        ],
    }


__all__ = [
    "is_cocoindex_io_cocoindex_available",
    "cocoindex_io_cocoindex_memory_add",
    "cocoindex_io_cocoindex_memory_search",
    "cocoindex_io_cocoindex_get_info",
]

if _COCOINDEX_IO_COCOINDEX_AVAILABLE:
    _logger.info("cocoindex adapter configured")
else:
    _logger.debug("cocoindex adapter not configured")
