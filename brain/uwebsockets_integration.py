"""uWebSockets integration for OKTIMAS.

uWebSockets (MIT) [437] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/uNetworking/uWebSockets

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UWEBSOCKETS_URL',)
_UWEBSOCKETS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UWEBSOCKETS_ENDPOINT = _val
        break
_UWEBSOCKETS_AVAILABLE = bool(_UWEBSOCKETS_ENDPOINT)
_UWEBSOCKETS_IMPORT_ERROR = None if _UWEBSOCKETS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the uWebSockets adapter"
)


_logger = logging.getLogger("oktimas.uwebsockets")


def is_uwebsockets_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UWEBSOCKETS_AVAILABLE


def uwebsockets_memory_add(text: str, namespace: str = "uwebsockets") -> str:
    """Store a note in the OKTIMAS memory layer under the uWebSockets namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def uwebsockets_memory_search(query: str, namespace: str = "uwebsockets", k: int = 3) -> list:
    """Search OKTIMAS memory for uWebSockets notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def uwebsockets_get_info() -> dict:
    """Return uWebSockets integration info for discovery/registry."""
    return {
        "name": "uWebSockets",
        "repo": "https://github.com/uNetworking/uWebSockets",
        "license": "MIT",
        "kind": "adapter",
        "available": _UWEBSOCKETS_AVAILABLE,
        "load_error": _UWEBSOCKETS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_uwebsockets_available",
            "uwebsockets_memory_add",
            "uwebsockets_memory_search",
        ],
    }


__all__ = [
    "is_uwebsockets_available",
    "uwebsockets_memory_add",
    "uwebsockets_memory_search",
    "uwebsockets_get_info",
]

if _UWEBSOCKETS_AVAILABLE:
    _logger.info("uWebSockets adapter configured")
else:
    _logger.debug("uWebSockets adapter not configured")
