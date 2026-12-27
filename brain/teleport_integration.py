"""Teleport integration for OKTIMAS.

Teleport (unverified) [275] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gravitational/teleport

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TELEPORT_URL',)
_TELEPORT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TELEPORT_ENDPOINT = _val
        break
_TELEPORT_AVAILABLE = bool(_TELEPORT_ENDPOINT)
_TELEPORT_IMPORT_ERROR = None if _TELEPORT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Teleport adapter"
)


_logger = logging.getLogger("oktimas.teleport")


def is_teleport_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TELEPORT_AVAILABLE


def teleport_memory_add(text: str, namespace: str = "teleport") -> str:
    """Store a note in the OKTIMAS memory layer under the Teleport namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def teleport_memory_search(query: str, namespace: str = "teleport", k: int = 3) -> list:
    """Search OKTIMAS memory for Teleport notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def teleport_get_info() -> dict:
    """Return Teleport integration info for discovery/registry."""
    return {
        "name": "Teleport",
        "repo": "https://github.com/gravitational/teleport",
        "license": "unverified",
        "kind": "adapter",
        "available": _TELEPORT_AVAILABLE,
        "load_error": _TELEPORT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_teleport_available",
            "teleport_memory_add",
            "teleport_memory_search",
        ],
    }


__all__ = [
    "is_teleport_available",
    "teleport_memory_add",
    "teleport_memory_search",
    "teleport_get_info",
]

if _TELEPORT_AVAILABLE:
    _logger.info("Teleport adapter configured")
else:
    _logger.debug("Teleport adapter not configured")
