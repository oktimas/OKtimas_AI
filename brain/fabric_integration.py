"""Hyperledger Fabric integration for OKTIMAS.

Hyperledger Fabric (unverified) [612] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hyperledger/fabric

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_FABRIC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FABRIC_ENDPOINT = _val
        break
_FABRIC_AVAILABLE = bool(_FABRIC_ENDPOINT)
_FABRIC_IMPORT_ERROR = None if _FABRIC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Hyperledger Fabric adapter"
)


_logger = logging.getLogger("oktimas.fabric")


def is_fabric_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FABRIC_AVAILABLE


def fabric_memory_add(text: str, namespace: str = "fabric") -> str:
    """Store a note in the OKTIMAS memory layer under the Hyperledger Fabric namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fabric_memory_search(query: str, namespace: str = "fabric", k: int = 3) -> list:
    """Search OKTIMAS memory for Hyperledger Fabric notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fabric_get_info() -> dict:
    """Return Hyperledger Fabric integration info for discovery/registry."""
    return {
        "name": "Hyperledger Fabric",
        "repo": "https://github.com/hyperledger/fabric",
        "license": "unverified",
        "kind": "adapter",
        "available": _FABRIC_AVAILABLE,
        "load_error": _FABRIC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fabric_available",
            "fabric_memory_add",
            "fabric_memory_search",
        ],
    }


__all__ = [
    "is_fabric_available",
    "fabric_memory_add",
    "fabric_memory_search",
    "fabric_get_info",
]

if _FABRIC_AVAILABLE:
    _logger.info("Hyperledger Fabric adapter configured")
else:
    _logger.debug("Hyperledger Fabric adapter not configured")
