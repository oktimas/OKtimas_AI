"""strapi/strapi integration for OKTIMAS.

strapi/strapi (license unverified) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/strapi/strapi

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('STRAPI_STRAPI_URL',)
_STRAPI_STRAPI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STRAPI_STRAPI_ENDPOINT = _val
        break
_STRAPI_STRAPI_AVAILABLE = bool(_STRAPI_STRAPI_ENDPOINT)
_STRAPI_STRAPI_IMPORT_ERROR = None if _STRAPI_STRAPI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the strapi/strapi adapter"
)


_logger = logging.getLogger("oktimas.strapi_strapi")


def is_strapi_strapi_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STRAPI_STRAPI_AVAILABLE


def strapi_strapi_memory_add(text: str, namespace: str = "strapi_strapi") -> str:
    """Store a note in the OKTIMAS memory layer under the strapi/strapi namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def strapi_strapi_memory_search(query: str, namespace: str = "strapi_strapi", k: int = 3) -> list:
    """Search OKTIMAS memory for strapi/strapi notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def strapi_strapi_get_info() -> dict:
    """Return strapi/strapi integration info for discovery/registry."""
    return {
        "name": "strapi/strapi",
        "repo": "https://github.com/strapi/strapi",
        "license": "unverified",
        "kind": "adapter",
        "available": _STRAPI_STRAPI_AVAILABLE,
        "load_error": _STRAPI_STRAPI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_strapi_strapi_available",
            "strapi_strapi_memory_add",
            "strapi_strapi_memory_search",
        ],
    }


__all__ = [
    "is_strapi_strapi_available",
    "strapi_strapi_memory_add",
    "strapi_strapi_memory_search",
    "strapi_strapi_get_info",
]

if _STRAPI_STRAPI_AVAILABLE:
    _logger.info("strapi/strapi adapter configured")
else:
    _logger.debug("strapi/strapi adapter not configured")
