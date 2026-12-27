"""Nominatim integration for OKTIMAS.

Nominatim (unverified) [777] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/osm-search/Nominatim

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_NOMINATIM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NOMINATIM_ENDPOINT = _val
        break
_NOMINATIM_AVAILABLE = bool(_NOMINATIM_ENDPOINT)
_NOMINATIM_IMPORT_ERROR = None if _NOMINATIM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Nominatim adapter"
)


_logger = logging.getLogger("oktimas.nominatim")


def is_nominatim_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NOMINATIM_AVAILABLE


def nominatim_memory_add(text: str, namespace: str = "nominatim") -> str:
    """Store a note in the OKTIMAS memory layer under the Nominatim namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nominatim_memory_search(query: str, namespace: str = "nominatim", k: int = 3) -> list:
    """Search OKTIMAS memory for Nominatim notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nominatim_get_info() -> dict:
    """Return Nominatim integration info for discovery/registry."""
    return {
        "name": "Nominatim",
        "repo": "https://github.com/osm-search/Nominatim",
        "license": "unverified",
        "kind": "adapter",
        "available": _NOMINATIM_AVAILABLE,
        "load_error": _NOMINATIM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nominatim_available",
            "nominatim_memory_add",
            "nominatim_memory_search",
        ],
    }


__all__ = [
    "is_nominatim_available",
    "nominatim_memory_add",
    "nominatim_memory_search",
    "nominatim_get_info",
]

if _NOMINATIM_AVAILABLE:
    _logger.info("Nominatim adapter configured")
else:
    _logger.debug("Nominatim adapter not configured")
