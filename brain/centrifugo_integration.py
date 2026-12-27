"""Centrifugo integration for OKTIMAS.

Centrifugo (unverified) [438] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/centrifugal/centrifugo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CENTRIFUGO_URL',)
_CENTRIFUGO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CENTRIFUGO_ENDPOINT = _val
        break
_CENTRIFUGO_AVAILABLE = bool(_CENTRIFUGO_ENDPOINT)
_CENTRIFUGO_IMPORT_ERROR = None if _CENTRIFUGO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Centrifugo adapter"
)


_logger = logging.getLogger("oktimas.centrifugo")


def is_centrifugo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CENTRIFUGO_AVAILABLE


def centrifugo_memory_add(text: str, namespace: str = "centrifugo") -> str:
    """Store a note in the OKTIMAS memory layer under the Centrifugo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def centrifugo_memory_search(query: str, namespace: str = "centrifugo", k: int = 3) -> list:
    """Search OKTIMAS memory for Centrifugo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def centrifugo_get_info() -> dict:
    """Return Centrifugo integration info for discovery/registry."""
    return {
        "name": "Centrifugo",
        "repo": "https://github.com/centrifugal/centrifugo",
        "license": "unverified",
        "kind": "adapter",
        "available": _CENTRIFUGO_AVAILABLE,
        "load_error": _CENTRIFUGO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_centrifugo_available",
            "centrifugo_memory_add",
            "centrifugo_memory_search",
        ],
    }


__all__ = [
    "is_centrifugo_available",
    "centrifugo_memory_add",
    "centrifugo_memory_search",
    "centrifugo_get_info",
]

if _CENTRIFUGO_AVAILABLE:
    _logger.info("Centrifugo adapter configured")
else:
    _logger.debug("Centrifugo adapter not configured")
