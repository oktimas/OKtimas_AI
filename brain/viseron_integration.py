"""Viseron integration for OKTIMAS.

Viseron (unverified) [123] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/roflcoopter/viseron

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VISERON_URL',)
_VISERON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VISERON_ENDPOINT = _val
        break
_VISERON_AVAILABLE = bool(_VISERON_ENDPOINT)
_VISERON_IMPORT_ERROR = None if _VISERON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Viseron adapter"
)


_logger = logging.getLogger("oktimas.viseron")


def is_viseron_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VISERON_AVAILABLE


def viseron_memory_add(text: str, namespace: str = "viseron") -> str:
    """Store a note in the OKTIMAS memory layer under the Viseron namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def viseron_memory_search(query: str, namespace: str = "viseron", k: int = 3) -> list:
    """Search OKTIMAS memory for Viseron notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def viseron_get_info() -> dict:
    """Return Viseron integration info for discovery/registry."""
    return {
        "name": "Viseron",
        "repo": "https://github.com/roflcoopter/viseron",
        "license": "unverified",
        "kind": "adapter",
        "available": _VISERON_AVAILABLE,
        "load_error": _VISERON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_viseron_available",
            "viseron_memory_add",
            "viseron_memory_search",
        ],
    }


__all__ = [
    "is_viseron_available",
    "viseron_memory_add",
    "viseron_memory_search",
    "viseron_get_info",
]

if _VISERON_AVAILABLE:
    _logger.info("Viseron adapter configured")
else:
    _logger.debug("Viseron adapter not configured")
