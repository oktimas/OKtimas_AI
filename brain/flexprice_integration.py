"""Flexprice integration for OKTIMAS.

Flexprice (unverified) [640] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/flexprice/flexprice

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_FLEXPRICE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FLEXPRICE_ENDPOINT = _val
        break
_FLEXPRICE_AVAILABLE = bool(_FLEXPRICE_ENDPOINT)
_FLEXPRICE_IMPORT_ERROR = None if _FLEXPRICE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Flexprice adapter"
)


_logger = logging.getLogger("oktimas.flexprice")


def is_flexprice_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FLEXPRICE_AVAILABLE


def flexprice_memory_add(text: str, namespace: str = "flexprice") -> str:
    """Store a note in the OKTIMAS memory layer under the Flexprice namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def flexprice_memory_search(query: str, namespace: str = "flexprice", k: int = 3) -> list:
    """Search OKTIMAS memory for Flexprice notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def flexprice_get_info() -> dict:
    """Return Flexprice integration info for discovery/registry."""
    return {
        "name": "Flexprice",
        "repo": "https://github.com/flexprice/flexprice",
        "license": "unverified",
        "kind": "adapter",
        "available": _FLEXPRICE_AVAILABLE,
        "load_error": _FLEXPRICE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_flexprice_available",
            "flexprice_memory_add",
            "flexprice_memory_search",
        ],
    }


__all__ = [
    "is_flexprice_available",
    "flexprice_memory_add",
    "flexprice_memory_search",
    "flexprice_get_info",
]

if _FLEXPRICE_AVAILABLE:
    _logger.info("Flexprice adapter configured")
else:
    _logger.debug("Flexprice adapter not configured")
