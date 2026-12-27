"""maxun integration for OKTIMAS.

maxun (license AGPL-3.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/getmaxun/maxun

License: AGPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GETMAXUN_MAXUN_URL',)
_GETMAXUN_MAXUN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GETMAXUN_MAXUN_ENDPOINT = _val
        break
_GETMAXUN_MAXUN_AVAILABLE = bool(_GETMAXUN_MAXUN_ENDPOINT)
_GETMAXUN_MAXUN_IMPORT_ERROR = None if _GETMAXUN_MAXUN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the maxun adapter"
)


_logger = logging.getLogger("oktimas.getmaxun_maxun")


def is_getmaxun_maxun_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GETMAXUN_MAXUN_AVAILABLE


def getmaxun_maxun_memory_add(text: str, namespace: str = "getmaxun_maxun") -> str:
    """Store a note in the OKTIMAS memory layer under the maxun namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def getmaxun_maxun_memory_search(query: str, namespace: str = "getmaxun_maxun", k: int = 3) -> list:
    """Search OKTIMAS memory for maxun notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def getmaxun_maxun_get_info() -> dict:
    """Return maxun integration info for discovery/registry."""
    return {
        "name": "maxun",
        "repo": "https://github.com/getmaxun/maxun",
        "license": "AGPL-3.0",
        "kind": "adapter",
        "available": _GETMAXUN_MAXUN_AVAILABLE,
        "load_error": _GETMAXUN_MAXUN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_getmaxun_maxun_available",
            "getmaxun_maxun_memory_add",
            "getmaxun_maxun_memory_search",
        ],
    }


__all__ = [
    "is_getmaxun_maxun_available",
    "getmaxun_maxun_memory_add",
    "getmaxun_maxun_memory_search",
    "getmaxun_maxun_get_info",
]

if _GETMAXUN_MAXUN_AVAILABLE:
    _logger.info("maxun adapter configured")
else:
    _logger.debug("maxun adapter not configured")
