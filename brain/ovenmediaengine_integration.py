"""OvenMediaEngine integration for OKTIMAS.

OvenMediaEngine (unverified) [131] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OvenMediaLabs/OvenMediaEngine

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OVENMEDIAENGINE_URL',)
_OVENMEDIAENGINE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OVENMEDIAENGINE_ENDPOINT = _val
        break
_OVENMEDIAENGINE_AVAILABLE = bool(_OVENMEDIAENGINE_ENDPOINT)
_OVENMEDIAENGINE_IMPORT_ERROR = None if _OVENMEDIAENGINE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OvenMediaEngine adapter"
)


_logger = logging.getLogger("oktimas.ovenmediaengine")


def is_ovenmediaengine_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OVENMEDIAENGINE_AVAILABLE


def ovenmediaengine_memory_add(text: str, namespace: str = "ovenmediaengine") -> str:
    """Store a note in the OKTIMAS memory layer under the OvenMediaEngine namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ovenmediaengine_memory_search(query: str, namespace: str = "ovenmediaengine", k: int = 3) -> list:
    """Search OKTIMAS memory for OvenMediaEngine notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ovenmediaengine_get_info() -> dict:
    """Return OvenMediaEngine integration info for discovery/registry."""
    return {
        "name": "OvenMediaEngine",
        "repo": "https://github.com/OvenMediaLabs/OvenMediaEngine",
        "license": "unverified",
        "kind": "adapter",
        "available": _OVENMEDIAENGINE_AVAILABLE,
        "load_error": _OVENMEDIAENGINE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ovenmediaengine_available",
            "ovenmediaengine_memory_add",
            "ovenmediaengine_memory_search",
        ],
    }


__all__ = [
    "is_ovenmediaengine_available",
    "ovenmediaengine_memory_add",
    "ovenmediaengine_memory_search",
    "ovenmediaengine_get_info",
]

if _OVENMEDIAENGINE_AVAILABLE:
    _logger.info("OvenMediaEngine adapter configured")
else:
    _logger.debug("OvenMediaEngine adapter not configured")
