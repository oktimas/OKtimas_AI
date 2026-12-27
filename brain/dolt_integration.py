"""Dolt integration for OKTIMAS.

Dolt (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dolthub/dolt

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DOLT_URL',)
_DOLT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DOLT_ENDPOINT = _val
        break
_DOLT_AVAILABLE = bool(_DOLT_ENDPOINT)
_DOLT_IMPORT_ERROR = None if _DOLT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Dolt adapter"
)


_logger = logging.getLogger("oktimas.dolt")


def is_dolt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DOLT_AVAILABLE


def dolt_memory_add(text: str, namespace: str = "dolt") -> str:
    """Store a note in the OKTIMAS memory layer under the Dolt namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dolt_memory_search(query: str, namespace: str = "dolt", k: int = 3) -> list:
    """Search OKTIMAS memory for Dolt notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dolt_get_info() -> dict:
    """Return Dolt integration info for discovery/registry."""
    return {
        "name": "Dolt",
        "repo": "https://github.com/dolthub/dolt",
        "license": "unverified",
        "kind": "adapter",
        "available": _DOLT_AVAILABLE,
        "load_error": _DOLT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dolt_available",
            "dolt_memory_add",
            "dolt_memory_search",
        ],
    }


__all__ = [
    "is_dolt_available",
    "dolt_memory_add",
    "dolt_memory_search",
    "dolt_get_info",
]

if _DOLT_AVAILABLE:
    _logger.info("Dolt adapter configured")
else:
    _logger.debug("Dolt adapter not configured")
