"""Sibyl-Memory integration for OKTIMAS.

Sibyl-Memory (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Sibyl-Labs/Sibyl-Memory

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SIBYL_MEMORY_URL',)
_SIBYL_MEMORY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SIBYL_MEMORY_ENDPOINT = _val
        break
_SIBYL_MEMORY_AVAILABLE = bool(_SIBYL_MEMORY_ENDPOINT)
_SIBYL_MEMORY_IMPORT_ERROR = None if _SIBYL_MEMORY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Sibyl-Memory adapter"
)


_logger = logging.getLogger("oktimas.sibyl_memory")


def is_sibyl_memory_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SIBYL_MEMORY_AVAILABLE


def sibyl_memory_memory_add(text: str, namespace: str = "sibyl_memory") -> str:
    """Store a note in the OKTIMAS memory layer under the Sibyl-Memory namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sibyl_memory_memory_search(query: str, namespace: str = "sibyl_memory", k: int = 3) -> list:
    """Search OKTIMAS memory for Sibyl-Memory notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sibyl_memory_get_info() -> dict:
    """Return Sibyl-Memory integration info for discovery/registry."""
    return {
        "name": "Sibyl-Memory",
        "repo": "https://github.com/Sibyl-Labs/Sibyl-Memory",
        "license": "unverified",
        "kind": "adapter",
        "available": _SIBYL_MEMORY_AVAILABLE,
        "load_error": _SIBYL_MEMORY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sibyl_memory_available",
            "sibyl_memory_memory_add",
            "sibyl_memory_memory_search",
        ],
    }


__all__ = [
    "is_sibyl_memory_available",
    "sibyl_memory_memory_add",
    "sibyl_memory_memory_search",
    "sibyl_memory_get_info",
]

if _SIBYL_MEMORY_AVAILABLE:
    _logger.info("Sibyl-Memory adapter configured")
else:
    _logger.debug("Sibyl-Memory adapter not configured")
