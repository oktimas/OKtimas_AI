"""Frigate integration for OKTIMAS.

Frigate (unverified) [122] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/blakeblackshear/frigate

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FRIGATE_URL',)
_FRIGATE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FRIGATE_ENDPOINT = _val
        break
_FRIGATE_AVAILABLE = bool(_FRIGATE_ENDPOINT)
_FRIGATE_IMPORT_ERROR = None if _FRIGATE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Frigate adapter"
)


_logger = logging.getLogger("oktimas.frigate")


def is_frigate_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FRIGATE_AVAILABLE


def frigate_memory_add(text: str, namespace: str = "frigate") -> str:
    """Store a note in the OKTIMAS memory layer under the Frigate namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def frigate_memory_search(query: str, namespace: str = "frigate", k: int = 3) -> list:
    """Search OKTIMAS memory for Frigate notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def frigate_get_info() -> dict:
    """Return Frigate integration info for discovery/registry."""
    return {
        "name": "Frigate",
        "repo": "https://github.com/blakeblackshear/frigate",
        "license": "unverified",
        "kind": "adapter",
        "available": _FRIGATE_AVAILABLE,
        "load_error": _FRIGATE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_frigate_available",
            "frigate_memory_add",
            "frigate_memory_search",
        ],
    }


__all__ = [
    "is_frigate_available",
    "frigate_memory_add",
    "frigate_memory_search",
    "frigate_get_info",
]

if _FRIGATE_AVAILABLE:
    _logger.info("Frigate adapter configured")
else:
    _logger.debug("Frigate adapter not configured")
