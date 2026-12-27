"""Portkey Gateway integration for OKTIMAS.

Portkey Gateway (Apache-2.0) [B26] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Portkey-AI/gateway

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PORTKEY_GATEWAY_URL',)
_PORTKEY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PORTKEY_ENDPOINT = _val
        break
_PORTKEY_AVAILABLE = bool(_PORTKEY_ENDPOINT)
_PORTKEY_IMPORT_ERROR = None if _PORTKEY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Portkey Gateway adapter"
)


_logger = logging.getLogger("oktimas.portkey")


def is_portkey_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PORTKEY_AVAILABLE


def portkey_memory_add(text: str, namespace: str = "portkey") -> str:
    """Store a note in the OKTIMAS memory layer under the Portkey Gateway namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def portkey_memory_search(query: str, namespace: str = "portkey", k: int = 3) -> list:
    """Search OKTIMAS memory for Portkey Gateway notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def portkey_get_info() -> dict:
    """Return Portkey Gateway integration info for discovery/registry."""
    return {
        "name": "Portkey Gateway",
        "repo": "https://github.com/Portkey-AI/gateway",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _PORTKEY_AVAILABLE,
        "load_error": _PORTKEY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_portkey_available",
            "portkey_memory_add",
            "portkey_memory_search",
        ],
    }


__all__ = [
    "is_portkey_available",
    "portkey_memory_add",
    "portkey_memory_search",
    "portkey_get_info",
]

if _PORTKEY_AVAILABLE:
    _logger.info("Portkey Gateway adapter configured")
else:
    _logger.debug("Portkey Gateway adapter not configured")
