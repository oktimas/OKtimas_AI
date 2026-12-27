"""AvalancheGo integration for OKTIMAS.

AvalancheGo (unverified) [503] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ava-labs/avalanchego

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AVALANCHEGO_URL',)
_AVALANCHEGO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AVALANCHEGO_ENDPOINT = _val
        break
_AVALANCHEGO_AVAILABLE = bool(_AVALANCHEGO_ENDPOINT)
_AVALANCHEGO_IMPORT_ERROR = None if _AVALANCHEGO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AvalancheGo adapter"
)


_logger = logging.getLogger("oktimas.avalanchego")


def is_avalanchego_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AVALANCHEGO_AVAILABLE


def avalanchego_memory_add(text: str, namespace: str = "avalanchego") -> str:
    """Store a note in the OKTIMAS memory layer under the AvalancheGo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def avalanchego_memory_search(query: str, namespace: str = "avalanchego", k: int = 3) -> list:
    """Search OKTIMAS memory for AvalancheGo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def avalanchego_get_info() -> dict:
    """Return AvalancheGo integration info for discovery/registry."""
    return {
        "name": "AvalancheGo",
        "repo": "https://github.com/ava-labs/avalanchego",
        "license": "unverified",
        "kind": "adapter",
        "available": _AVALANCHEGO_AVAILABLE,
        "load_error": _AVALANCHEGO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_avalanchego_available",
            "avalanchego_memory_add",
            "avalanchego_memory_search",
        ],
    }


__all__ = [
    "is_avalanchego_available",
    "avalanchego_memory_add",
    "avalanchego_memory_search",
    "avalanchego_get_info",
]

if _AVALANCHEGO_AVAILABLE:
    _logger.info("AvalancheGo adapter configured")
else:
    _logger.debug("AvalancheGo adapter not configured")
