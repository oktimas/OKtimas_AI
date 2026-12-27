"""Baileys integration for OKTIMAS.

WhatsApp Web JS library; use via local gateway bridge.
https://github.com/WhiskeySockets/Baileys

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BAILEYS_GATEWAY_URL',)
_BAILEYS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BAILEYS_ENDPOINT = _val
        break
_BAILEYS_AVAILABLE = bool(_BAILEYS_ENDPOINT)
_BAILEYS_IMPORT_ERROR = None if _BAILEYS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Baileys adapter"
)


_logger = logging.getLogger("oktimas.baileys")


def is_baileys_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BAILEYS_AVAILABLE


def baileys_memory_add(text: str, namespace: str = "baileys") -> str:
    """Store a note in the OKTIMAS memory layer under the Baileys namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def baileys_memory_search(query: str, namespace: str = "baileys", k: int = 3) -> list:
    """Search OKTIMAS memory for Baileys notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def baileys_get_info() -> dict:
    """Return Baileys integration info for discovery/registry."""
    return {
        "name": "Baileys",
        "repo": "https://github.com/WhiskeySockets/Baileys",
        "license": "MIT",
        "kind": "adapter",
        "available": _BAILEYS_AVAILABLE,
        "load_error": _BAILEYS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_baileys_available",
            "baileys_memory_add",
            "baileys_memory_search",
        ],
    }


__all__ = [
    "is_baileys_available",
    "baileys_memory_add",
    "baileys_memory_search",
    "baileys_get_info",
]

if _BAILEYS_AVAILABLE:
    _logger.info("Baileys adapter configured")
else:
    _logger.debug("Baileys adapter not configured")
