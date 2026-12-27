"""Earth Engine API integration for OKTIMAS.

Earth Engine API (unverified) [852] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/google/earthengine-api

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_EARTHENGINE_API_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EARTHENGINE_API_ENDPOINT = _val
        break
_EARTHENGINE_API_AVAILABLE = bool(_EARTHENGINE_API_ENDPOINT)
_EARTHENGINE_API_IMPORT_ERROR = None if _EARTHENGINE_API_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Earth Engine API adapter"
)


_logger = logging.getLogger("oktimas.earthengine_api")


def is_earthengine_api_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EARTHENGINE_API_AVAILABLE


def earthengine_api_memory_add(text: str, namespace: str = "earthengine_api") -> str:
    """Store a note in the OKTIMAS memory layer under the Earth Engine API namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def earthengine_api_memory_search(query: str, namespace: str = "earthengine_api", k: int = 3) -> list:
    """Search OKTIMAS memory for Earth Engine API notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def earthengine_api_get_info() -> dict:
    """Return Earth Engine API integration info for discovery/registry."""
    return {
        "name": "Earth Engine API",
        "repo": "https://github.com/google/earthengine-api",
        "license": "unverified",
        "kind": "adapter",
        "available": _EARTHENGINE_API_AVAILABLE,
        "load_error": _EARTHENGINE_API_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_earthengine_api_available",
            "earthengine_api_memory_add",
            "earthengine_api_memory_search",
        ],
    }


__all__ = [
    "is_earthengine_api_available",
    "earthengine_api_memory_add",
    "earthengine_api_memory_search",
    "earthengine_api_get_info",
]

if _EARTHENGINE_API_AVAILABLE:
    _logger.info("Earth Engine API adapter configured")
else:
    _logger.debug("Earth Engine API adapter not configured")
