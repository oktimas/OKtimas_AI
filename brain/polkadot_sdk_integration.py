"""Polkadot SDK integration for OKTIMAS.

Polkadot SDK (unverified) [502] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/paritytech/polkadot-sdk

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('POLKADOT_SDK_URL',)
_POLKADOT_SDK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _POLKADOT_SDK_ENDPOINT = _val
        break
_POLKADOT_SDK_AVAILABLE = bool(_POLKADOT_SDK_ENDPOINT)
_POLKADOT_SDK_IMPORT_ERROR = None if _POLKADOT_SDK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Polkadot SDK adapter"
)


_logger = logging.getLogger("oktimas.polkadot_sdk")


def is_polkadot_sdk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _POLKADOT_SDK_AVAILABLE


def polkadot_sdk_memory_add(text: str, namespace: str = "polkadot_sdk") -> str:
    """Store a note in the OKTIMAS memory layer under the Polkadot SDK namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def polkadot_sdk_memory_search(query: str, namespace: str = "polkadot_sdk", k: int = 3) -> list:
    """Search OKTIMAS memory for Polkadot SDK notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def polkadot_sdk_get_info() -> dict:
    """Return Polkadot SDK integration info for discovery/registry."""
    return {
        "name": "Polkadot SDK",
        "repo": "https://github.com/paritytech/polkadot-sdk",
        "license": "unverified",
        "kind": "adapter",
        "available": _POLKADOT_SDK_AVAILABLE,
        "load_error": _POLKADOT_SDK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_polkadot_sdk_available",
            "polkadot_sdk_memory_add",
            "polkadot_sdk_memory_search",
        ],
    }


__all__ = [
    "is_polkadot_sdk_available",
    "polkadot_sdk_memory_add",
    "polkadot_sdk_memory_search",
    "polkadot_sdk_get_info",
]

if _POLKADOT_SDK_AVAILABLE:
    _logger.info("Polkadot SDK adapter configured")
else:
    _logger.debug("Polkadot SDK adapter not configured")
