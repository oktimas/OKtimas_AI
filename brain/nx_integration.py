"""nx integration for OKTIMAS.

nx (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nrwl/nx

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NX_URL',)
_NX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NX_ENDPOINT = _val
        break
_NX_AVAILABLE = bool(_NX_ENDPOINT)
_NX_IMPORT_ERROR = None if _NX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nx adapter"
)


_logger = logging.getLogger("oktimas.nx")


def is_nx_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NX_AVAILABLE


def nx_memory_add(text: str, namespace: str = "nx") -> str:
    """Store a note in the OKTIMAS memory layer under the nx namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nx_memory_search(query: str, namespace: str = "nx", k: int = 3) -> list:
    """Search OKTIMAS memory for nx notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nx_get_info() -> dict:
    """Return nx integration info for discovery/registry."""
    return {
        "name": "nx",
        "repo": "https://github.com/nrwl/nx",
        "license": "unverified",
        "kind": "adapter",
        "available": _NX_AVAILABLE,
        "load_error": _NX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nx_available",
            "nx_memory_add",
            "nx_memory_search",
        ],
    }


__all__ = [
    "is_nx_available",
    "nx_memory_add",
    "nx_memory_search",
    "nx_get_info",
]

if _NX_AVAILABLE:
    _logger.info("nx adapter configured")
else:
    _logger.debug("nx adapter not configured")
