"""Conductor integration for OKTIMAS.

Conductor (unverified) [558] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/conductor-oss/conductor

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CONDUCTOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CONDUCTOR_ENDPOINT = _val
        break
_CONDUCTOR_AVAILABLE = bool(_CONDUCTOR_ENDPOINT)
_CONDUCTOR_IMPORT_ERROR = None if _CONDUCTOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Conductor adapter"
)


_logger = logging.getLogger("oktimas.conductor")


def is_conductor_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CONDUCTOR_AVAILABLE


def conductor_memory_add(text: str, namespace: str = "conductor") -> str:
    """Store a note in the OKTIMAS memory layer under the Conductor namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def conductor_memory_search(query: str, namespace: str = "conductor", k: int = 3) -> list:
    """Search OKTIMAS memory for Conductor notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def conductor_get_info() -> dict:
    """Return Conductor integration info for discovery/registry."""
    return {
        "name": "Conductor",
        "repo": "https://github.com/conductor-oss/conductor",
        "license": "unverified",
        "kind": "adapter",
        "available": _CONDUCTOR_AVAILABLE,
        "load_error": _CONDUCTOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_conductor_available",
            "conductor_memory_add",
            "conductor_memory_search",
        ],
    }


__all__ = [
    "is_conductor_available",
    "conductor_memory_add",
    "conductor_memory_search",
    "conductor_get_info",
]

if _CONDUCTOR_AVAILABLE:
    _logger.info("Conductor adapter configured")
else:
    _logger.debug("Conductor adapter not configured")
