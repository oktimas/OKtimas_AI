"""router integration for OKTIMAS.

router (Apache-2.0) [76] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/weave-os/router

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ROUTER_URL',)
_ROUTER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ROUTER_ENDPOINT = _val
        break
_ROUTER_AVAILABLE = bool(_ROUTER_ENDPOINT)
_ROUTER_IMPORT_ERROR = None if _ROUTER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the router adapter"
)


_logger = logging.getLogger("oktimas.router")


def is_router_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ROUTER_AVAILABLE


def router_memory_add(text: str, namespace: str = "router") -> str:
    """Store a note in the OKTIMAS memory layer under the router namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def router_memory_search(query: str, namespace: str = "router", k: int = 3) -> list:
    """Search OKTIMAS memory for router notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def router_get_info() -> dict:
    """Return router integration info for discovery/registry."""
    return {
        "name": "router",
        "repo": "https://github.com/weave-os/router",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _ROUTER_AVAILABLE,
        "load_error": _ROUTER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_router_available",
            "router_memory_add",
            "router_memory_search",
        ],
    }


__all__ = [
    "is_router_available",
    "router_memory_add",
    "router_memory_search",
    "router_get_info",
]

if _ROUTER_AVAILABLE:
    _logger.info("router adapter configured")
else:
    _logger.debug("router adapter not configured")
