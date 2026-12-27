"""Safecast/safecastapi integration for OKTIMAS.

Safecast/safecastapi (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Safecast/safecastapi

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SAFECAST_SAFECASTAPI_URL',)
_SAFECAST_SAFECASTAPI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SAFECAST_SAFECASTAPI_ENDPOINT = _val
        break
_SAFECAST_SAFECASTAPI_AVAILABLE = bool(_SAFECAST_SAFECASTAPI_ENDPOINT)
_SAFECAST_SAFECASTAPI_IMPORT_ERROR = None if _SAFECAST_SAFECASTAPI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Safecast/safecastapi adapter"
)


_logger = logging.getLogger("oktimas.safecast_safecastapi")


def is_safecast_safecastapi_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SAFECAST_SAFECASTAPI_AVAILABLE


def safecast_safecastapi_memory_add(text: str, namespace: str = "safecast_safecastapi") -> str:
    """Store a note in the OKTIMAS memory layer under the Safecast/safecastapi namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def safecast_safecastapi_memory_search(query: str, namespace: str = "safecast_safecastapi", k: int = 3) -> list:
    """Search OKTIMAS memory for Safecast/safecastapi notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def safecast_safecastapi_get_info() -> dict:
    """Return Safecast/safecastapi integration info for discovery/registry."""
    return {
        "name": "Safecast/safecastapi",
        "repo": "https://github.com/Safecast/safecastapi",
        "license": "unverified",
        "kind": "adapter",
        "available": _SAFECAST_SAFECASTAPI_AVAILABLE,
        "load_error": _SAFECAST_SAFECASTAPI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_safecast_safecastapi_available",
            "safecast_safecastapi_memory_add",
            "safecast_safecastapi_memory_search",
        ],
    }


__all__ = [
    "is_safecast_safecastapi_available",
    "safecast_safecastapi_memory_add",
    "safecast_safecastapi_memory_search",
    "safecast_safecastapi_get_info",
]

if _SAFECAST_SAFECASTAPI_AVAILABLE:
    _logger.info("Safecast/safecastapi adapter configured")
else:
    _logger.debug("Safecast/safecastapi adapter not configured")
