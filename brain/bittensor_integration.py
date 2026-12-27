"""Bittensor integration for OKTIMAS.

Bittensor (unverified) [400] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/RaoFoundation/bittensor

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BITTENSOR_URL',)
_BITTENSOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BITTENSOR_ENDPOINT = _val
        break
_BITTENSOR_AVAILABLE = bool(_BITTENSOR_ENDPOINT)
_BITTENSOR_IMPORT_ERROR = None if _BITTENSOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Bittensor adapter"
)


_logger = logging.getLogger("oktimas.bittensor")


def is_bittensor_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BITTENSOR_AVAILABLE


def bittensor_memory_add(text: str, namespace: str = "bittensor") -> str:
    """Store a note in the OKTIMAS memory layer under the Bittensor namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bittensor_memory_search(query: str, namespace: str = "bittensor", k: int = 3) -> list:
    """Search OKTIMAS memory for Bittensor notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bittensor_get_info() -> dict:
    """Return Bittensor integration info for discovery/registry."""
    return {
        "name": "Bittensor",
        "repo": "https://github.com/RaoFoundation/bittensor",
        "license": "unverified",
        "kind": "adapter",
        "available": _BITTENSOR_AVAILABLE,
        "load_error": _BITTENSOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bittensor_available",
            "bittensor_memory_add",
            "bittensor_memory_search",
        ],
    }


__all__ = [
    "is_bittensor_available",
    "bittensor_memory_add",
    "bittensor_memory_search",
    "bittensor_get_info",
]

if _BITTENSOR_AVAILABLE:
    _logger.info("Bittensor adapter configured")
else:
    _logger.debug("Bittensor adapter not configured")
