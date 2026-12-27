"""Daydreams integration for OKTIMAS.

Daydreams (unverified) [490] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/daydreamsai/daydreams

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DAYDREAMS_URL',)
_DAYDREAMS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DAYDREAMS_ENDPOINT = _val
        break
_DAYDREAMS_AVAILABLE = bool(_DAYDREAMS_ENDPOINT)
_DAYDREAMS_IMPORT_ERROR = None if _DAYDREAMS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Daydreams adapter"
)


_logger = logging.getLogger("oktimas.daydreams")


def is_daydreams_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DAYDREAMS_AVAILABLE


def daydreams_memory_add(text: str, namespace: str = "daydreams") -> str:
    """Store a note in the OKTIMAS memory layer under the Daydreams namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def daydreams_memory_search(query: str, namespace: str = "daydreams", k: int = 3) -> list:
    """Search OKTIMAS memory for Daydreams notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def daydreams_get_info() -> dict:
    """Return Daydreams integration info for discovery/registry."""
    return {
        "name": "Daydreams",
        "repo": "https://github.com/daydreamsai/daydreams",
        "license": "unverified",
        "kind": "adapter",
        "available": _DAYDREAMS_AVAILABLE,
        "load_error": _DAYDREAMS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_daydreams_available",
            "daydreams_memory_add",
            "daydreams_memory_search",
        ],
    }


__all__ = [
    "is_daydreams_available",
    "daydreams_memory_add",
    "daydreams_memory_search",
    "daydreams_get_info",
]

if _DAYDREAMS_AVAILABLE:
    _logger.info("Daydreams adapter configured")
else:
    _logger.debug("Daydreams adapter not configured")
