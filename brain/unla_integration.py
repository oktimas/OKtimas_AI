"""Unla integration for OKTIMAS.

Unla (unverified) [233] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/AmoyLab/Unla

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UNLA_URL',)
_UNLA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UNLA_ENDPOINT = _val
        break
_UNLA_AVAILABLE = bool(_UNLA_ENDPOINT)
_UNLA_IMPORT_ERROR = None if _UNLA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Unla adapter"
)


_logger = logging.getLogger("oktimas.unla")


def is_unla_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UNLA_AVAILABLE


def unla_memory_add(text: str, namespace: str = "unla") -> str:
    """Store a note in the OKTIMAS memory layer under the Unla namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def unla_memory_search(query: str, namespace: str = "unla", k: int = 3) -> list:
    """Search OKTIMAS memory for Unla notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def unla_get_info() -> dict:
    """Return Unla integration info for discovery/registry."""
    return {
        "name": "Unla",
        "repo": "https://github.com/AmoyLab/Unla",
        "license": "unverified",
        "kind": "adapter",
        "available": _UNLA_AVAILABLE,
        "load_error": _UNLA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_unla_available",
            "unla_memory_add",
            "unla_memory_search",
        ],
    }


__all__ = [
    "is_unla_available",
    "unla_memory_add",
    "unla_memory_search",
    "unla_get_info",
]

if _UNLA_AVAILABLE:
    _logger.info("Unla adapter configured")
else:
    _logger.debug("Unla adapter not configured")
