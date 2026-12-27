"""Boavizta/boaviztapi integration for OKTIMAS.

Boavizta/boaviztapi (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Boavizta/boaviztapi

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BOAVIZTA_BOAVIZTAPI_URL',)
_BOAVIZTA_BOAVIZTAPI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BOAVIZTA_BOAVIZTAPI_ENDPOINT = _val
        break
_BOAVIZTA_BOAVIZTAPI_AVAILABLE = bool(_BOAVIZTA_BOAVIZTAPI_ENDPOINT)
_BOAVIZTA_BOAVIZTAPI_IMPORT_ERROR = None if _BOAVIZTA_BOAVIZTAPI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Boavizta/boaviztapi adapter"
)


_logger = logging.getLogger("oktimas.boavizta_boaviztapi")


def is_boavizta_boaviztapi_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BOAVIZTA_BOAVIZTAPI_AVAILABLE


def boavizta_boaviztapi_memory_add(text: str, namespace: str = "boavizta_boaviztapi") -> str:
    """Store a note in the OKTIMAS memory layer under the Boavizta/boaviztapi namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def boavizta_boaviztapi_memory_search(query: str, namespace: str = "boavizta_boaviztapi", k: int = 3) -> list:
    """Search OKTIMAS memory for Boavizta/boaviztapi notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def boavizta_boaviztapi_get_info() -> dict:
    """Return Boavizta/boaviztapi integration info for discovery/registry."""
    return {
        "name": "Boavizta/boaviztapi",
        "repo": "https://github.com/Boavizta/boaviztapi",
        "license": "unverified",
        "kind": "adapter",
        "available": _BOAVIZTA_BOAVIZTAPI_AVAILABLE,
        "load_error": _BOAVIZTA_BOAVIZTAPI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_boavizta_boaviztapi_available",
            "boavizta_boaviztapi_memory_add",
            "boavizta_boaviztapi_memory_search",
        ],
    }


__all__ = [
    "is_boavizta_boaviztapi_available",
    "boavizta_boaviztapi_memory_add",
    "boavizta_boaviztapi_memory_search",
    "boavizta_boaviztapi_get_info",
]

if _BOAVIZTA_BOAVIZTAPI_AVAILABLE:
    _logger.info("Boavizta/boaviztapi adapter configured")
else:
    _logger.debug("Boavizta/boaviztapi adapter not configured")
