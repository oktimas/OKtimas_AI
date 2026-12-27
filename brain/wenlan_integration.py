"""Wenlan integration for OKTIMAS.

Wenlan (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wenlan-app/wenlan

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WENLAN_URL',)
_WENLAN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WENLAN_ENDPOINT = _val
        break
_WENLAN_AVAILABLE = bool(_WENLAN_ENDPOINT)
_WENLAN_IMPORT_ERROR = None if _WENLAN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Wenlan adapter"
)


_logger = logging.getLogger("oktimas.wenlan")


def is_wenlan_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WENLAN_AVAILABLE


def wenlan_memory_add(text: str, namespace: str = "wenlan") -> str:
    """Store a note in the OKTIMAS memory layer under the Wenlan namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wenlan_memory_search(query: str, namespace: str = "wenlan", k: int = 3) -> list:
    """Search OKTIMAS memory for Wenlan notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wenlan_get_info() -> dict:
    """Return Wenlan integration info for discovery/registry."""
    return {
        "name": "Wenlan",
        "repo": "https://github.com/wenlan-app/wenlan",
        "license": "unverified",
        "kind": "adapter",
        "available": _WENLAN_AVAILABLE,
        "load_error": _WENLAN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wenlan_available",
            "wenlan_memory_add",
            "wenlan_memory_search",
        ],
    }


__all__ = [
    "is_wenlan_available",
    "wenlan_memory_add",
    "wenlan_memory_search",
    "wenlan_get_info",
]

if _WENLAN_AVAILABLE:
    _logger.info("Wenlan adapter configured")
else:
    _logger.debug("Wenlan adapter not configured")
