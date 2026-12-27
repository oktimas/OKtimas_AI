"""Appium integration for OKTIMAS.

Appium (unverified) [49] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/appium/appium

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('APPIUM_URL',)
_APPIUM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _APPIUM_ENDPOINT = _val
        break
_APPIUM_AVAILABLE = bool(_APPIUM_ENDPOINT)
_APPIUM_IMPORT_ERROR = None if _APPIUM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Appium adapter"
)


_logger = logging.getLogger("oktimas.appium")


def is_appium_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _APPIUM_AVAILABLE


def appium_memory_add(text: str, namespace: str = "appium") -> str:
    """Store a note in the OKTIMAS memory layer under the Appium namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def appium_memory_search(query: str, namespace: str = "appium", k: int = 3) -> list:
    """Search OKTIMAS memory for Appium notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def appium_get_info() -> dict:
    """Return Appium integration info for discovery/registry."""
    return {
        "name": "Appium",
        "repo": "https://github.com/appium/appium",
        "license": "unverified",
        "kind": "adapter",
        "available": _APPIUM_AVAILABLE,
        "load_error": _APPIUM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_appium_available",
            "appium_memory_add",
            "appium_memory_search",
        ],
    }


__all__ = [
    "is_appium_available",
    "appium_memory_add",
    "appium_memory_search",
    "appium_get_info",
]

if _APPIUM_AVAILABLE:
    _logger.info("Appium adapter configured")
else:
    _logger.debug("Appium adapter not configured")
