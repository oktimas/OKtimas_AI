"""movebank/movebank-api integration for OKTIMAS.

movebank/movebank-api (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/movebank/movebank-api

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MOVEBANK_MOVEBANK_API_URL',)
_MOVEBANK_MOVEBANK_API_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MOVEBANK_MOVEBANK_API_ENDPOINT = _val
        break
_MOVEBANK_MOVEBANK_API_AVAILABLE = bool(_MOVEBANK_MOVEBANK_API_ENDPOINT)
_MOVEBANK_MOVEBANK_API_IMPORT_ERROR = None if _MOVEBANK_MOVEBANK_API_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the movebank/movebank-api adapter"
)


_logger = logging.getLogger("oktimas.movebank_movebank_api")


def is_movebank_movebank_api_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MOVEBANK_MOVEBANK_API_AVAILABLE


def movebank_movebank_api_memory_add(text: str, namespace: str = "movebank_movebank_api") -> str:
    """Store a note in the OKTIMAS memory layer under the movebank/movebank-api namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def movebank_movebank_api_memory_search(query: str, namespace: str = "movebank_movebank_api", k: int = 3) -> list:
    """Search OKTIMAS memory for movebank/movebank-api notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def movebank_movebank_api_get_info() -> dict:
    """Return movebank/movebank-api integration info for discovery/registry."""
    return {
        "name": "movebank/movebank-api",
        "repo": "https://github.com/movebank/movebank-api",
        "license": "unverified",
        "kind": "adapter",
        "available": _MOVEBANK_MOVEBANK_API_AVAILABLE,
        "load_error": _MOVEBANK_MOVEBANK_API_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_movebank_movebank_api_available",
            "movebank_movebank_api_memory_add",
            "movebank_movebank_api_memory_search",
        ],
    }


__all__ = [
    "is_movebank_movebank_api_available",
    "movebank_movebank_api_memory_add",
    "movebank_movebank_api_memory_search",
    "movebank_movebank_api_get_info",
]

if _MOVEBANK_MOVEBANK_API_AVAILABLE:
    _logger.info("movebank/movebank-api adapter configured")
else:
    _logger.debug("movebank/movebank-api adapter not configured")
