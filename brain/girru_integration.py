"""Girru integration for OKTIMAS.

Girru (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Dpro-at/Girru

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GIRRU_URL',)
_GIRRU_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GIRRU_ENDPOINT = _val
        break
_GIRRU_AVAILABLE = bool(_GIRRU_ENDPOINT)
_GIRRU_IMPORT_ERROR = None if _GIRRU_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Girru adapter"
)


_logger = logging.getLogger("oktimas.girru")


def is_girru_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GIRRU_AVAILABLE


def girru_memory_add(text: str, namespace: str = "girru") -> str:
    """Store a note in the OKTIMAS memory layer under the Girru namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def girru_memory_search(query: str, namespace: str = "girru", k: int = 3) -> list:
    """Search OKTIMAS memory for Girru notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def girru_get_info() -> dict:
    """Return Girru integration info for discovery/registry."""
    return {
        "name": "Girru",
        "repo": "https://github.com/Dpro-at/Girru",
        "license": "unverified",
        "kind": "adapter",
        "available": _GIRRU_AVAILABLE,
        "load_error": _GIRRU_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_girru_available",
            "girru_memory_add",
            "girru_memory_search",
        ],
    }


__all__ = [
    "is_girru_available",
    "girru_memory_add",
    "girru_memory_search",
    "girru_get_info",
]

if _GIRRU_AVAILABLE:
    _logger.info("Girru adapter configured")
else:
    _logger.debug("Girru adapter not configured")
