"""getnikola/nikola integration for OKTIMAS.

getnikola/nikola (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/getnikola/nikola

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GETNIKOLA_NIKOLA_URL',)
_GETNIKOLA_NIKOLA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GETNIKOLA_NIKOLA_ENDPOINT = _val
        break
_GETNIKOLA_NIKOLA_AVAILABLE = bool(_GETNIKOLA_NIKOLA_ENDPOINT)
_GETNIKOLA_NIKOLA_IMPORT_ERROR = None if _GETNIKOLA_NIKOLA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the getnikola/nikola adapter"
)


_logger = logging.getLogger("oktimas.getnikola_nikola")


def is_getnikola_nikola_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GETNIKOLA_NIKOLA_AVAILABLE


def getnikola_nikola_memory_add(text: str, namespace: str = "getnikola_nikola") -> str:
    """Store a note in the OKTIMAS memory layer under the getnikola/nikola namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def getnikola_nikola_memory_search(query: str, namespace: str = "getnikola_nikola", k: int = 3) -> list:
    """Search OKTIMAS memory for getnikola/nikola notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def getnikola_nikola_get_info() -> dict:
    """Return getnikola/nikola integration info for discovery/registry."""
    return {
        "name": "getnikola/nikola",
        "repo": "https://github.com/getnikola/nikola",
        "license": "unverified",
        "kind": "adapter",
        "available": _GETNIKOLA_NIKOLA_AVAILABLE,
        "load_error": _GETNIKOLA_NIKOLA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_getnikola_nikola_available",
            "getnikola_nikola_memory_add",
            "getnikola_nikola_memory_search",
        ],
    }


__all__ = [
    "is_getnikola_nikola_available",
    "getnikola_nikola_memory_add",
    "getnikola_nikola_memory_search",
    "getnikola_nikola_get_info",
]

if _GETNIKOLA_NIKOLA_AVAILABLE:
    _logger.info("getnikola/nikola adapter configured")
else:
    _logger.debug("getnikola/nikola adapter not configured")
