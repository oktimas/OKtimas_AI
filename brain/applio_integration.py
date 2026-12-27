"""Applio integration for OKTIMAS.

Applio (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/iahispano/applio

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('APPLIO_URL',)
_APPLIO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _APPLIO_ENDPOINT = _val
        break
_APPLIO_AVAILABLE = bool(_APPLIO_ENDPOINT)
_APPLIO_IMPORT_ERROR = None if _APPLIO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Applio adapter"
)


_logger = logging.getLogger("oktimas.applio")


def is_applio_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _APPLIO_AVAILABLE


def applio_memory_add(text: str, namespace: str = "applio") -> str:
    """Store a note in the OKTIMAS memory layer under the Applio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def applio_memory_search(query: str, namespace: str = "applio", k: int = 3) -> list:
    """Search OKTIMAS memory for Applio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def applio_get_info() -> dict:
    """Return Applio integration info for discovery/registry."""
    return {
        "name": "Applio",
        "repo": "https://github.com/iahispano/applio",
        "license": "unverified",
        "kind": "adapter",
        "available": _APPLIO_AVAILABLE,
        "load_error": _APPLIO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_applio_available",
            "applio_memory_add",
            "applio_memory_search",
        ],
    }


__all__ = [
    "is_applio_available",
    "applio_memory_add",
    "applio_memory_search",
    "applio_get_info",
]

if _APPLIO_AVAILABLE:
    _logger.info("Applio adapter configured")
else:
    _logger.debug("Applio adapter not configured")
