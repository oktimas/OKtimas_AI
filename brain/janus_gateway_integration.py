"""Janus Gateway integration for OKTIMAS.

Janus Gateway (unverified) [129] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/meetecho/janus-gateway

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JANUS_GATEWAY_URL',)
_JANUS_GATEWAY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JANUS_GATEWAY_ENDPOINT = _val
        break
_JANUS_GATEWAY_AVAILABLE = bool(_JANUS_GATEWAY_ENDPOINT)
_JANUS_GATEWAY_IMPORT_ERROR = None if _JANUS_GATEWAY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Janus Gateway adapter"
)


_logger = logging.getLogger("oktimas.janus_gateway")


def is_janus_gateway_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JANUS_GATEWAY_AVAILABLE


def janus_gateway_memory_add(text: str, namespace: str = "janus_gateway") -> str:
    """Store a note in the OKTIMAS memory layer under the Janus Gateway namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def janus_gateway_memory_search(query: str, namespace: str = "janus_gateway", k: int = 3) -> list:
    """Search OKTIMAS memory for Janus Gateway notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def janus_gateway_get_info() -> dict:
    """Return Janus Gateway integration info for discovery/registry."""
    return {
        "name": "Janus Gateway",
        "repo": "https://github.com/meetecho/janus-gateway",
        "license": "unverified",
        "kind": "adapter",
        "available": _JANUS_GATEWAY_AVAILABLE,
        "load_error": _JANUS_GATEWAY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_janus_gateway_available",
            "janus_gateway_memory_add",
            "janus_gateway_memory_search",
        ],
    }


__all__ = [
    "is_janus_gateway_available",
    "janus_gateway_memory_add",
    "janus_gateway_memory_search",
    "janus_gateway_get_info",
]

if _JANUS_GATEWAY_AVAILABLE:
    _logger.info("Janus Gateway adapter configured")
else:
    _logger.debug("Janus Gateway adapter not configured")
