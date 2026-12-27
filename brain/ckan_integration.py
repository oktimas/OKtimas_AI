"""CKAN integration for OKTIMAS.

CKAN (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ckan/ckan

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CKAN_URL',)
_CKAN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CKAN_ENDPOINT = _val
        break
_CKAN_AVAILABLE = bool(_CKAN_ENDPOINT)
_CKAN_IMPORT_ERROR = None if _CKAN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CKAN adapter"
)


_logger = logging.getLogger("oktimas.ckan")


def is_ckan_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CKAN_AVAILABLE


def ckan_memory_add(text: str, namespace: str = "ckan") -> str:
    """Store a note in the OKTIMAS memory layer under the CKAN namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ckan_memory_search(query: str, namespace: str = "ckan", k: int = 3) -> list:
    """Search OKTIMAS memory for CKAN notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ckan_get_info() -> dict:
    """Return CKAN integration info for discovery/registry."""
    return {
        "name": "CKAN",
        "repo": "https://github.com/ckan/ckan",
        "license": "unverified",
        "kind": "adapter",
        "available": _CKAN_AVAILABLE,
        "load_error": _CKAN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ckan_available",
            "ckan_memory_add",
            "ckan_memory_search",
        ],
    }


__all__ = [
    "is_ckan_available",
    "ckan_memory_add",
    "ckan_memory_search",
    "ckan_get_info",
]

if _CKAN_AVAILABLE:
    _logger.info("CKAN adapter configured")
else:
    _logger.debug("CKAN adapter not configured")
