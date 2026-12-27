"""Neurite integration for OKTIMAS.

Neurite (MIT) [70] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/satellitecomponent/Neurite

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NEURITE_URL',)
_NEURITE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NEURITE_ENDPOINT = _val
        break
_NEURITE_AVAILABLE = bool(_NEURITE_ENDPOINT)
_NEURITE_IMPORT_ERROR = None if _NEURITE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Neurite adapter"
)


_logger = logging.getLogger("oktimas.neurite")


def is_neurite_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NEURITE_AVAILABLE


def neurite_memory_add(text: str, namespace: str = "neurite") -> str:
    """Store a note in the OKTIMAS memory layer under the Neurite namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def neurite_memory_search(query: str, namespace: str = "neurite", k: int = 3) -> list:
    """Search OKTIMAS memory for Neurite notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def neurite_get_info() -> dict:
    """Return Neurite integration info for discovery/registry."""
    return {
        "name": "Neurite",
        "repo": "https://github.com/satellitecomponent/Neurite",
        "license": "MIT",
        "kind": "adapter",
        "available": _NEURITE_AVAILABLE,
        "load_error": _NEURITE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_neurite_available",
            "neurite_memory_add",
            "neurite_memory_search",
        ],
    }


__all__ = [
    "is_neurite_available",
    "neurite_memory_add",
    "neurite_memory_search",
    "neurite_get_info",
]

if _NEURITE_AVAILABLE:
    _logger.info("Neurite adapter configured")
else:
    _logger.debug("Neurite adapter not configured")
