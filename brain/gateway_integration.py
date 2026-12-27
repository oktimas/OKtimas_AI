"""portkey-gateway integration for OKTIMAS.

portkey-gateway (unverified) [1504] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Portkey-AI/gateway

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_GATEWAY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GATEWAY_ENDPOINT = _val
        break
_GATEWAY_AVAILABLE = bool(_GATEWAY_ENDPOINT)
_GATEWAY_IMPORT_ERROR = None if _GATEWAY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the portkey-gateway adapter"
)


_logger = logging.getLogger("oktimas.gateway")


def is_gateway_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GATEWAY_AVAILABLE


def gateway_memory_add(text: str, namespace: str = "gateway") -> str:
    """Store a note in the OKTIMAS memory layer under the portkey-gateway namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gateway_memory_search(query: str, namespace: str = "gateway", k: int = 3) -> list:
    """Search OKTIMAS memory for portkey-gateway notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gateway_get_info() -> dict:
    """Return portkey-gateway integration info for discovery/registry."""
    return {
        "name": "portkey-gateway",
        "repo": "https://github.com/Portkey-AI/gateway",
        "license": "unverified",
        "kind": "adapter",
        "available": _GATEWAY_AVAILABLE,
        "load_error": _GATEWAY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gateway_available",
            "gateway_memory_add",
            "gateway_memory_search",
        ],
    }


__all__ = [
    "is_gateway_available",
    "gateway_memory_add",
    "gateway_memory_search",
    "gateway_get_info",
]

if _GATEWAY_AVAILABLE:
    _logger.info("portkey-gateway adapter configured")
else:
    _logger.debug("portkey-gateway adapter not configured")
