"""Zenoh integration for OKTIMAS.

Zenoh (unverified) [246] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/eclipse-zenoh/zenoh

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ZENOH_URL',)
_ZENOH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZENOH_ENDPOINT = _val
        break
_ZENOH_AVAILABLE = bool(_ZENOH_ENDPOINT)
_ZENOH_IMPORT_ERROR = None if _ZENOH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Zenoh adapter"
)


_logger = logging.getLogger("oktimas.zenoh")


def is_zenoh_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZENOH_AVAILABLE


def zenoh_memory_add(text: str, namespace: str = "zenoh") -> str:
    """Store a note in the OKTIMAS memory layer under the Zenoh namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zenoh_memory_search(query: str, namespace: str = "zenoh", k: int = 3) -> list:
    """Search OKTIMAS memory for Zenoh notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zenoh_get_info() -> dict:
    """Return Zenoh integration info for discovery/registry."""
    return {
        "name": "Zenoh",
        "repo": "https://github.com/eclipse-zenoh/zenoh",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZENOH_AVAILABLE,
        "load_error": _ZENOH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zenoh_available",
            "zenoh_memory_add",
            "zenoh_memory_search",
        ],
    }


__all__ = [
    "is_zenoh_available",
    "zenoh_memory_add",
    "zenoh_memory_search",
    "zenoh_get_info",
]

if _ZENOH_AVAILABLE:
    _logger.info("Zenoh adapter configured")
else:
    _logger.debug("Zenoh adapter not configured")
