"""ARASAAC/arasaac-api integration for OKTIMAS.

ARASAAC/arasaac-api (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ARASAAC/arasaac-api

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ARASAAC_ARASAAC_API_URL',)
_ARASAAC_ARASAAC_API_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ARASAAC_ARASAAC_API_ENDPOINT = _val
        break
_ARASAAC_ARASAAC_API_AVAILABLE = bool(_ARASAAC_ARASAAC_API_ENDPOINT)
_ARASAAC_ARASAAC_API_IMPORT_ERROR = None if _ARASAAC_ARASAAC_API_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ARASAAC/arasaac-api adapter"
)


_logger = logging.getLogger("oktimas.arasaac_arasaac_api")


def is_arasaac_arasaac_api_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ARASAAC_ARASAAC_API_AVAILABLE


def arasaac_arasaac_api_memory_add(text: str, namespace: str = "arasaac_arasaac_api") -> str:
    """Store a note in the OKTIMAS memory layer under the ARASAAC/arasaac-api namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def arasaac_arasaac_api_memory_search(query: str, namespace: str = "arasaac_arasaac_api", k: int = 3) -> list:
    """Search OKTIMAS memory for ARASAAC/arasaac-api notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def arasaac_arasaac_api_get_info() -> dict:
    """Return ARASAAC/arasaac-api integration info for discovery/registry."""
    return {
        "name": "ARASAAC/arasaac-api",
        "repo": "https://github.com/ARASAAC/arasaac-api",
        "license": "unverified",
        "kind": "adapter",
        "available": _ARASAAC_ARASAAC_API_AVAILABLE,
        "load_error": _ARASAAC_ARASAAC_API_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_arasaac_arasaac_api_available",
            "arasaac_arasaac_api_memory_add",
            "arasaac_arasaac_api_memory_search",
        ],
    }


__all__ = [
    "is_arasaac_arasaac_api_available",
    "arasaac_arasaac_api_memory_add",
    "arasaac_arasaac_api_memory_search",
    "arasaac_arasaac_api_get_info",
]

if _ARASAAC_ARASAAC_API_AVAILABLE:
    _logger.info("ARASAAC/arasaac-api adapter configured")
else:
    _logger.debug("ARASAAC/arasaac-api adapter not configured")
