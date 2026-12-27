"""9router integration for OKTIMAS.

9router (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/decolua/9router

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('R_9ROUTER_URL',)
_R_9ROUTER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _R_9ROUTER_ENDPOINT = _val
        break
_R_9ROUTER_AVAILABLE = bool(_R_9ROUTER_ENDPOINT)
_R_9ROUTER_IMPORT_ERROR = None if _R_9ROUTER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the 9router adapter"
)


_logger = logging.getLogger("oktimas.r_9router")


def is_r_9router_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _R_9ROUTER_AVAILABLE


def r_9router_memory_add(text: str, namespace: str = "r_9router") -> str:
    """Store a note in the OKTIMAS memory layer under the 9router namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def r_9router_memory_search(query: str, namespace: str = "r_9router", k: int = 3) -> list:
    """Search OKTIMAS memory for 9router notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def r_9router_get_info() -> dict:
    """Return 9router integration info for discovery/registry."""
    return {
        "name": "9router",
        "repo": "https://github.com/decolua/9router",
        "license": "unverified",
        "kind": "adapter",
        "available": _R_9ROUTER_AVAILABLE,
        "load_error": _R_9ROUTER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_r_9router_available",
            "r_9router_memory_add",
            "r_9router_memory_search",
        ],
    }


__all__ = [
    "is_r_9router_available",
    "r_9router_memory_add",
    "r_9router_memory_search",
    "r_9router_get_info",
]

if _R_9ROUTER_AVAILABLE:
    _logger.info("9router adapter configured")
else:
    _logger.debug("9router adapter not configured")
