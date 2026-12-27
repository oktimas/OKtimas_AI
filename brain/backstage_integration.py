"""Backstage integration for OKTIMAS.

Backstage (unverified) [409] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/backstage/backstage

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_BACKSTAGE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BACKSTAGE_ENDPOINT = _val
        break
_BACKSTAGE_AVAILABLE = bool(_BACKSTAGE_ENDPOINT)
_BACKSTAGE_IMPORT_ERROR = None if _BACKSTAGE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Backstage adapter"
)


_logger = logging.getLogger("oktimas.backstage")


def is_backstage_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BACKSTAGE_AVAILABLE


def backstage_memory_add(text: str, namespace: str = "backstage") -> str:
    """Store a note in the OKTIMAS memory layer under the Backstage namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def backstage_memory_search(query: str, namespace: str = "backstage", k: int = 3) -> list:
    """Search OKTIMAS memory for Backstage notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def backstage_get_info() -> dict:
    """Return Backstage integration info for discovery/registry."""
    return {
        "name": "Backstage",
        "repo": "https://github.com/backstage/backstage",
        "license": "unverified",
        "kind": "adapter",
        "available": _BACKSTAGE_AVAILABLE,
        "load_error": _BACKSTAGE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_backstage_available",
            "backstage_memory_add",
            "backstage_memory_search",
        ],
    }


__all__ = [
    "is_backstage_available",
    "backstage_memory_add",
    "backstage_memory_search",
    "backstage_get_info",
]

if _BACKSTAGE_AVAILABLE:
    _logger.info("Backstage adapter configured")
else:
    _logger.debug("Backstage adapter not configured")
