"""Boundary integration for OKTIMAS.

Boundary (unverified) [276] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hashicorp/boundary

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BOUNDARY_URL',)
_BOUNDARY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BOUNDARY_ENDPOINT = _val
        break
_BOUNDARY_AVAILABLE = bool(_BOUNDARY_ENDPOINT)
_BOUNDARY_IMPORT_ERROR = None if _BOUNDARY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Boundary adapter"
)


_logger = logging.getLogger("oktimas.boundary")


def is_boundary_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BOUNDARY_AVAILABLE


def boundary_memory_add(text: str, namespace: str = "boundary") -> str:
    """Store a note in the OKTIMAS memory layer under the Boundary namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def boundary_memory_search(query: str, namespace: str = "boundary", k: int = 3) -> list:
    """Search OKTIMAS memory for Boundary notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def boundary_get_info() -> dict:
    """Return Boundary integration info for discovery/registry."""
    return {
        "name": "Boundary",
        "repo": "https://github.com/hashicorp/boundary",
        "license": "unverified",
        "kind": "adapter",
        "available": _BOUNDARY_AVAILABLE,
        "load_error": _BOUNDARY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_boundary_available",
            "boundary_memory_add",
            "boundary_memory_search",
        ],
    }


__all__ = [
    "is_boundary_available",
    "boundary_memory_add",
    "boundary_memory_search",
    "boundary_get_info",
]

if _BOUNDARY_AVAILABLE:
    _logger.info("Boundary adapter configured")
else:
    _logger.debug("Boundary adapter not configured")
