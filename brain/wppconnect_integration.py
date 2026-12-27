"""WPPConnect integration for OKTIMAS.

WPPConnect (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wppconnect-team/wppconnect

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WPPCONNECT_URL',)
_WPPCONNECT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WPPCONNECT_ENDPOINT = _val
        break
_WPPCONNECT_AVAILABLE = bool(_WPPCONNECT_ENDPOINT)
_WPPCONNECT_IMPORT_ERROR = None if _WPPCONNECT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the WPPConnect adapter"
)


_logger = logging.getLogger("oktimas.wppconnect")


def is_wppconnect_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WPPCONNECT_AVAILABLE


def wppconnect_memory_add(text: str, namespace: str = "wppconnect") -> str:
    """Store a note in the OKTIMAS memory layer under the WPPConnect namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wppconnect_memory_search(query: str, namespace: str = "wppconnect", k: int = 3) -> list:
    """Search OKTIMAS memory for WPPConnect notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wppconnect_get_info() -> dict:
    """Return WPPConnect integration info for discovery/registry."""
    return {
        "name": "WPPConnect",
        "repo": "https://github.com/wppconnect-team/wppconnect",
        "license": "unverified",
        "kind": "adapter",
        "available": _WPPCONNECT_AVAILABLE,
        "load_error": _WPPCONNECT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wppconnect_available",
            "wppconnect_memory_add",
            "wppconnect_memory_search",
        ],
    }


__all__ = [
    "is_wppconnect_available",
    "wppconnect_memory_add",
    "wppconnect_memory_search",
    "wppconnect_get_info",
]

if _WPPCONNECT_AVAILABLE:
    _logger.info("WPPConnect adapter configured")
else:
    _logger.debug("WPPConnect adapter not configured")
