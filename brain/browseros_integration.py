"""BrowserOS integration for OKTIMAS.

BrowserOS (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/browseros-ai/browseros

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BROWSEROS_URL',)
_BROWSEROS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BROWSEROS_ENDPOINT = _val
        break
_BROWSEROS_AVAILABLE = bool(_BROWSEROS_ENDPOINT)
_BROWSEROS_IMPORT_ERROR = None if _BROWSEROS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BrowserOS adapter"
)


_logger = logging.getLogger("oktimas.browseros")


def is_browseros_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BROWSEROS_AVAILABLE


def browseros_memory_add(text: str, namespace: str = "browseros") -> str:
    """Store a note in the OKTIMAS memory layer under the BrowserOS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def browseros_memory_search(query: str, namespace: str = "browseros", k: int = 3) -> list:
    """Search OKTIMAS memory for BrowserOS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def browseros_get_info() -> dict:
    """Return BrowserOS integration info for discovery/registry."""
    return {
        "name": "BrowserOS",
        "repo": "https://github.com/browseros-ai/browseros",
        "license": "unverified",
        "kind": "adapter",
        "available": _BROWSEROS_AVAILABLE,
        "load_error": _BROWSEROS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_browseros_available",
            "browseros_memory_add",
            "browseros_memory_search",
        ],
    }


__all__ = [
    "is_browseros_available",
    "browseros_memory_add",
    "browseros_memory_search",
    "browseros_get_info",
]

if _BROWSEROS_AVAILABLE:
    _logger.info("BrowserOS adapter configured")
else:
    _logger.debug("BrowserOS adapter not configured")
