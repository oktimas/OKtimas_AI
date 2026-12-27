"""Planka integration for OKTIMAS.

Planka (unverified) [765] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/plankanban/planka

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_PLANKA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PLANKA_ENDPOINT = _val
        break
_PLANKA_AVAILABLE = bool(_PLANKA_ENDPOINT)
_PLANKA_IMPORT_ERROR = None if _PLANKA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Planka adapter"
)


_logger = logging.getLogger("oktimas.planka")


def is_planka_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PLANKA_AVAILABLE


def planka_memory_add(text: str, namespace: str = "planka") -> str:
    """Store a note in the OKTIMAS memory layer under the Planka namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def planka_memory_search(query: str, namespace: str = "planka", k: int = 3) -> list:
    """Search OKTIMAS memory for Planka notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def planka_get_info() -> dict:
    """Return Planka integration info for discovery/registry."""
    return {
        "name": "Planka",
        "repo": "https://github.com/plankanban/planka",
        "license": "unverified",
        "kind": "adapter",
        "available": _PLANKA_AVAILABLE,
        "load_error": _PLANKA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_planka_available",
            "planka_memory_add",
            "planka_memory_search",
        ],
    }


__all__ = [
    "is_planka_available",
    "planka_memory_add",
    "planka_memory_search",
    "planka_get_info",
]

if _PLANKA_AVAILABLE:
    _logger.info("Planka adapter configured")
else:
    _logger.debug("Planka adapter not configured")
