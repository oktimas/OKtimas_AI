"""Coinbase CDP SDK integration for OKTIMAS.

Coinbase CDP SDK (unverified) [486] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/coinbase/cdp-sdk

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COINBASE_CDP_SDK_URL',)
_COINBASE_CDP_SDK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COINBASE_CDP_SDK_ENDPOINT = _val
        break
_COINBASE_CDP_SDK_AVAILABLE = bool(_COINBASE_CDP_SDK_ENDPOINT)
_COINBASE_CDP_SDK_IMPORT_ERROR = None if _COINBASE_CDP_SDK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Coinbase CDP SDK adapter"
)


_logger = logging.getLogger("oktimas.coinbase_cdp_sdk")


def is_coinbase_cdp_sdk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COINBASE_CDP_SDK_AVAILABLE


def coinbase_cdp_sdk_memory_add(text: str, namespace: str = "coinbase_cdp_sdk") -> str:
    """Store a note in the OKTIMAS memory layer under the Coinbase CDP SDK namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def coinbase_cdp_sdk_memory_search(query: str, namespace: str = "coinbase_cdp_sdk", k: int = 3) -> list:
    """Search OKTIMAS memory for Coinbase CDP SDK notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def coinbase_cdp_sdk_get_info() -> dict:
    """Return Coinbase CDP SDK integration info for discovery/registry."""
    return {
        "name": "Coinbase CDP SDK",
        "repo": "https://github.com/coinbase/cdp-sdk",
        "license": "unverified",
        "kind": "adapter",
        "available": _COINBASE_CDP_SDK_AVAILABLE,
        "load_error": _COINBASE_CDP_SDK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_coinbase_cdp_sdk_available",
            "coinbase_cdp_sdk_memory_add",
            "coinbase_cdp_sdk_memory_search",
        ],
    }


__all__ = [
    "is_coinbase_cdp_sdk_available",
    "coinbase_cdp_sdk_memory_add",
    "coinbase_cdp_sdk_memory_search",
    "coinbase_cdp_sdk_get_info",
]

if _COINBASE_CDP_SDK_AVAILABLE:
    _logger.info("Coinbase CDP SDK adapter configured")
else:
    _logger.debug("Coinbase CDP SDK adapter not configured")
