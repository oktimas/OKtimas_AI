"""Zendriver integration for OKTIMAS.

Zendriver (unverified) [36] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cdpdriver/zendriver

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ZENDRIVER_URL',)
_ZENDRIVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZENDRIVER_ENDPOINT = _val
        break
_ZENDRIVER_AVAILABLE = bool(_ZENDRIVER_ENDPOINT)
_ZENDRIVER_IMPORT_ERROR = None if _ZENDRIVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Zendriver adapter"
)


_logger = logging.getLogger("oktimas.zendriver")


def is_zendriver_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZENDRIVER_AVAILABLE


def zendriver_memory_add(text: str, namespace: str = "zendriver") -> str:
    """Store a note in the OKTIMAS memory layer under the Zendriver namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zendriver_memory_search(query: str, namespace: str = "zendriver", k: int = 3) -> list:
    """Search OKTIMAS memory for Zendriver notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zendriver_get_info() -> dict:
    """Return Zendriver integration info for discovery/registry."""
    return {
        "name": "Zendriver",
        "repo": "https://github.com/cdpdriver/zendriver",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZENDRIVER_AVAILABLE,
        "load_error": _ZENDRIVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zendriver_available",
            "zendriver_memory_add",
            "zendriver_memory_search",
        ],
    }


__all__ = [
    "is_zendriver_available",
    "zendriver_memory_add",
    "zendriver_memory_search",
    "zendriver_get_info",
]

if _ZENDRIVER_AVAILABLE:
    _logger.info("Zendriver adapter configured")
else:
    _logger.debug("Zendriver adapter not configured")
