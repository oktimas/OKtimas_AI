"""Cosmos SDK integration for OKTIMAS.

Cosmos SDK (unverified) [501] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cosmos/cosmos-sdk

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COSMOS_SDK_URL',)
_COSMOS_SDK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COSMOS_SDK_ENDPOINT = _val
        break
_COSMOS_SDK_AVAILABLE = bool(_COSMOS_SDK_ENDPOINT)
_COSMOS_SDK_IMPORT_ERROR = None if _COSMOS_SDK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Cosmos SDK adapter"
)


_logger = logging.getLogger("oktimas.cosmos_sdk")


def is_cosmos_sdk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COSMOS_SDK_AVAILABLE


def cosmos_sdk_memory_add(text: str, namespace: str = "cosmos_sdk") -> str:
    """Store a note in the OKTIMAS memory layer under the Cosmos SDK namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cosmos_sdk_memory_search(query: str, namespace: str = "cosmos_sdk", k: int = 3) -> list:
    """Search OKTIMAS memory for Cosmos SDK notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cosmos_sdk_get_info() -> dict:
    """Return Cosmos SDK integration info for discovery/registry."""
    return {
        "name": "Cosmos SDK",
        "repo": "https://github.com/cosmos/cosmos-sdk",
        "license": "unverified",
        "kind": "adapter",
        "available": _COSMOS_SDK_AVAILABLE,
        "load_error": _COSMOS_SDK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cosmos_sdk_available",
            "cosmos_sdk_memory_add",
            "cosmos_sdk_memory_search",
        ],
    }


__all__ = [
    "is_cosmos_sdk_available",
    "cosmos_sdk_memory_add",
    "cosmos_sdk_memory_search",
    "cosmos_sdk_get_info",
]

if _COSMOS_SDK_AVAILABLE:
    _logger.info("Cosmos SDK adapter configured")
else:
    _logger.debug("Cosmos SDK adapter not configured")
