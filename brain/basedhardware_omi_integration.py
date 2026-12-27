"""omi integration for OKTIMAS.

omi (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/basedhardware/omi

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BASEDHARDWARE_OMI_URL',)
_BASEDHARDWARE_OMI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BASEDHARDWARE_OMI_ENDPOINT = _val
        break
_BASEDHARDWARE_OMI_AVAILABLE = bool(_BASEDHARDWARE_OMI_ENDPOINT)
_BASEDHARDWARE_OMI_IMPORT_ERROR = None if _BASEDHARDWARE_OMI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the omi adapter"
)


_logger = logging.getLogger("oktimas.basedhardware_omi")


def is_basedhardware_omi_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BASEDHARDWARE_OMI_AVAILABLE


def basedhardware_omi_memory_add(text: str, namespace: str = "basedhardware_omi") -> str:
    """Store a note in the OKTIMAS memory layer under the omi namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def basedhardware_omi_memory_search(query: str, namespace: str = "basedhardware_omi", k: int = 3) -> list:
    """Search OKTIMAS memory for omi notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def basedhardware_omi_get_info() -> dict:
    """Return omi integration info for discovery/registry."""
    return {
        "name": "omi",
        "repo": "https://github.com/basedhardware/omi",
        "license": "MIT",
        "kind": "adapter",
        "available": _BASEDHARDWARE_OMI_AVAILABLE,
        "load_error": _BASEDHARDWARE_OMI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_basedhardware_omi_available",
            "basedhardware_omi_memory_add",
            "basedhardware_omi_memory_search",
        ],
    }


__all__ = [
    "is_basedhardware_omi_available",
    "basedhardware_omi_memory_add",
    "basedhardware_omi_memory_search",
    "basedhardware_omi_get_info",
]

if _BASEDHARDWARE_OMI_AVAILABLE:
    _logger.info("omi adapter configured")
else:
    _logger.debug("omi adapter not configured")
