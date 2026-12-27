"""DKAN integration for OKTIMAS.

DKAN (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/getdkan/dkan

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DKAN_URL',)
_DKAN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DKAN_ENDPOINT = _val
        break
_DKAN_AVAILABLE = bool(_DKAN_ENDPOINT)
_DKAN_IMPORT_ERROR = None if _DKAN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DKAN adapter"
)


_logger = logging.getLogger("oktimas.dkan")


def is_dkan_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DKAN_AVAILABLE


def dkan_memory_add(text: str, namespace: str = "dkan") -> str:
    """Store a note in the OKTIMAS memory layer under the DKAN namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dkan_memory_search(query: str, namespace: str = "dkan", k: int = 3) -> list:
    """Search OKTIMAS memory for DKAN notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dkan_get_info() -> dict:
    """Return DKAN integration info for discovery/registry."""
    return {
        "name": "DKAN",
        "repo": "https://github.com/getdkan/dkan",
        "license": "unverified",
        "kind": "adapter",
        "available": _DKAN_AVAILABLE,
        "load_error": _DKAN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dkan_available",
            "dkan_memory_add",
            "dkan_memory_search",
        ],
    }


__all__ = [
    "is_dkan_available",
    "dkan_memory_add",
    "dkan_memory_search",
    "dkan_get_info",
]

if _DKAN_AVAILABLE:
    _logger.info("DKAN adapter configured")
else:
    _logger.debug("DKAN adapter not configured")
