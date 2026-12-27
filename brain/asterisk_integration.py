"""Asterisk integration for OKTIMAS.

Asterisk (unverified) [699] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/asterisk/asterisk

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ASTERISK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ASTERISK_ENDPOINT = _val
        break
_ASTERISK_AVAILABLE = bool(_ASTERISK_ENDPOINT)
_ASTERISK_IMPORT_ERROR = None if _ASTERISK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Asterisk adapter"
)


_logger = logging.getLogger("oktimas.asterisk")


def is_asterisk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ASTERISK_AVAILABLE


def asterisk_memory_add(text: str, namespace: str = "asterisk") -> str:
    """Store a note in the OKTIMAS memory layer under the Asterisk namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def asterisk_memory_search(query: str, namespace: str = "asterisk", k: int = 3) -> list:
    """Search OKTIMAS memory for Asterisk notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def asterisk_get_info() -> dict:
    """Return Asterisk integration info for discovery/registry."""
    return {
        "name": "Asterisk",
        "repo": "https://github.com/asterisk/asterisk",
        "license": "unverified",
        "kind": "adapter",
        "available": _ASTERISK_AVAILABLE,
        "load_error": _ASTERISK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_asterisk_available",
            "asterisk_memory_add",
            "asterisk_memory_search",
        ],
    }


__all__ = [
    "is_asterisk_available",
    "asterisk_memory_add",
    "asterisk_memory_search",
    "asterisk_get_info",
]

if _ASTERISK_AVAILABLE:
    _logger.info("Asterisk adapter configured")
else:
    _logger.debug("Asterisk adapter not configured")
