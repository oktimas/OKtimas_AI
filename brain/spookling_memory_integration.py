"""Spookling-Memory integration for OKTIMAS.

Spookling-Memory (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Spookling/spookling-memory

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SPOOKLING_MEMORY_URL',)
_SPOOKLING_MEMORY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SPOOKLING_MEMORY_ENDPOINT = _val
        break
_SPOOKLING_MEMORY_AVAILABLE = bool(_SPOOKLING_MEMORY_ENDPOINT)
_SPOOKLING_MEMORY_IMPORT_ERROR = None if _SPOOKLING_MEMORY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Spookling-Memory adapter"
)


_logger = logging.getLogger("oktimas.spookling_memory")


def is_spookling_memory_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SPOOKLING_MEMORY_AVAILABLE


def spookling_memory_memory_add(text: str, namespace: str = "spookling_memory") -> str:
    """Store a note in the OKTIMAS memory layer under the Spookling-Memory namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def spookling_memory_memory_search(query: str, namespace: str = "spookling_memory", k: int = 3) -> list:
    """Search OKTIMAS memory for Spookling-Memory notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def spookling_memory_get_info() -> dict:
    """Return Spookling-Memory integration info for discovery/registry."""
    return {
        "name": "Spookling-Memory",
        "repo": "https://github.com/Spookling/spookling-memory",
        "license": "unverified",
        "kind": "adapter",
        "available": _SPOOKLING_MEMORY_AVAILABLE,
        "load_error": _SPOOKLING_MEMORY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_spookling_memory_available",
            "spookling_memory_memory_add",
            "spookling_memory_memory_search",
        ],
    }


__all__ = [
    "is_spookling_memory_available",
    "spookling_memory_memory_add",
    "spookling_memory_memory_search",
    "spookling_memory_get_info",
]

if _SPOOKLING_MEMORY_AVAILABLE:
    _logger.info("Spookling-Memory adapter configured")
else:
    _logger.debug("Spookling-Memory adapter not configured")
