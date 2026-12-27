"""HivisionIDPhotos integration for OKTIMAS.

HivisionIDPhotos (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Zeyi-Lin/HivisionIDPhotos

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HIVISIONIDPHOTOS_URL',)
_HIVISIONIDPHOTOS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HIVISIONIDPHOTOS_ENDPOINT = _val
        break
_HIVISIONIDPHOTOS_AVAILABLE = bool(_HIVISIONIDPHOTOS_ENDPOINT)
_HIVISIONIDPHOTOS_IMPORT_ERROR = None if _HIVISIONIDPHOTOS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the HivisionIDPhotos adapter"
)


_logger = logging.getLogger("oktimas.hivisionidphotos")


def is_hivisionidphotos_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HIVISIONIDPHOTOS_AVAILABLE


def hivisionidphotos_memory_add(text: str, namespace: str = "hivisionidphotos") -> str:
    """Store a note in the OKTIMAS memory layer under the HivisionIDPhotos namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hivisionidphotos_memory_search(query: str, namespace: str = "hivisionidphotos", k: int = 3) -> list:
    """Search OKTIMAS memory for HivisionIDPhotos notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hivisionidphotos_get_info() -> dict:
    """Return HivisionIDPhotos integration info for discovery/registry."""
    return {
        "name": "HivisionIDPhotos",
        "repo": "https://github.com/Zeyi-Lin/HivisionIDPhotos",
        "license": "unverified",
        "kind": "adapter",
        "available": _HIVISIONIDPHOTOS_AVAILABLE,
        "load_error": _HIVISIONIDPHOTOS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hivisionidphotos_available",
            "hivisionidphotos_memory_add",
            "hivisionidphotos_memory_search",
        ],
    }


__all__ = [
    "is_hivisionidphotos_available",
    "hivisionidphotos_memory_add",
    "hivisionidphotos_memory_search",
    "hivisionidphotos_get_info",
]

if _HIVISIONIDPHOTOS_AVAILABLE:
    _logger.info("HivisionIDPhotos adapter configured")
else:
    _logger.debug("HivisionIDPhotos adapter not configured")
