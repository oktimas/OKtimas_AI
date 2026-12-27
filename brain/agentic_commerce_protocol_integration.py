"""Agentic Commerce Protocol integration for OKTIMAS.

Agentic Commerce Protocol (unverified) [484] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/agentic-commerce-protocol/agentic-commerce-protocol

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENTIC_COMMERCE_PROTOCOL_URL',)
_AGENTIC_COMMERCE_PROTOCOL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTIC_COMMERCE_PROTOCOL_ENDPOINT = _val
        break
_AGENTIC_COMMERCE_PROTOCOL_AVAILABLE = bool(_AGENTIC_COMMERCE_PROTOCOL_ENDPOINT)
_AGENTIC_COMMERCE_PROTOCOL_IMPORT_ERROR = None if _AGENTIC_COMMERCE_PROTOCOL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Agentic Commerce Protocol adapter"
)


_logger = logging.getLogger("oktimas.agentic_commerce_protocol")


def is_agentic_commerce_protocol_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTIC_COMMERCE_PROTOCOL_AVAILABLE


def agentic_commerce_protocol_memory_add(text: str, namespace: str = "agentic_commerce_protocol") -> str:
    """Store a note in the OKTIMAS memory layer under the Agentic Commerce Protocol namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentic_commerce_protocol_memory_search(query: str, namespace: str = "agentic_commerce_protocol", k: int = 3) -> list:
    """Search OKTIMAS memory for Agentic Commerce Protocol notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentic_commerce_protocol_get_info() -> dict:
    """Return Agentic Commerce Protocol integration info for discovery/registry."""
    return {
        "name": "Agentic Commerce Protocol",
        "repo": "https://github.com/agentic-commerce-protocol/agentic-commerce-protocol",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENTIC_COMMERCE_PROTOCOL_AVAILABLE,
        "load_error": _AGENTIC_COMMERCE_PROTOCOL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agentic_commerce_protocol_available",
            "agentic_commerce_protocol_memory_add",
            "agentic_commerce_protocol_memory_search",
        ],
    }


__all__ = [
    "is_agentic_commerce_protocol_available",
    "agentic_commerce_protocol_memory_add",
    "agentic_commerce_protocol_memory_search",
    "agentic_commerce_protocol_get_info",
]

if _AGENTIC_COMMERCE_PROTOCOL_AVAILABLE:
    _logger.info("Agentic Commerce Protocol adapter configured")
else:
    _logger.debug("Agentic Commerce Protocol adapter not configured")
