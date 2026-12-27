"""Cartographer integration for OKTIMAS.

Cartographer (unverified) [168] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cartographer-project/cartographer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CARTOGRAPHER_URL',)
_CARTOGRAPHER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CARTOGRAPHER_ENDPOINT = _val
        break
_CARTOGRAPHER_AVAILABLE = bool(_CARTOGRAPHER_ENDPOINT)
_CARTOGRAPHER_IMPORT_ERROR = None if _CARTOGRAPHER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Cartographer adapter"
)


_logger = logging.getLogger("oktimas.cartographer")


def is_cartographer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CARTOGRAPHER_AVAILABLE


def cartographer_memory_add(text: str, namespace: str = "cartographer") -> str:
    """Store a note in the OKTIMAS memory layer under the Cartographer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cartographer_memory_search(query: str, namespace: str = "cartographer", k: int = 3) -> list:
    """Search OKTIMAS memory for Cartographer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cartographer_get_info() -> dict:
    """Return Cartographer integration info for discovery/registry."""
    return {
        "name": "Cartographer",
        "repo": "https://github.com/cartographer-project/cartographer",
        "license": "unverified",
        "kind": "adapter",
        "available": _CARTOGRAPHER_AVAILABLE,
        "load_error": _CARTOGRAPHER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cartographer_available",
            "cartographer_memory_add",
            "cartographer_memory_search",
        ],
    }


__all__ = [
    "is_cartographer_available",
    "cartographer_memory_add",
    "cartographer_memory_search",
    "cartographer_get_info",
]

if _CARTOGRAPHER_AVAILABLE:
    _logger.info("Cartographer adapter configured")
else:
    _logger.debug("Cartographer adapter not configured")
