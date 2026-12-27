"""Reachy 2 SDK integration for OKTIMAS.

Reachy 2 SDK (unverified) [549] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pollen-robotics/reachy2-sdk

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('REACHY_2_SDK_URL',)
_REACHY_2_SDK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REACHY_2_SDK_ENDPOINT = _val
        break
_REACHY_2_SDK_AVAILABLE = bool(_REACHY_2_SDK_ENDPOINT)
_REACHY_2_SDK_IMPORT_ERROR = None if _REACHY_2_SDK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Reachy 2 SDK adapter"
)


_logger = logging.getLogger("oktimas.reachy_2_sdk")


def is_reachy_2_sdk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REACHY_2_SDK_AVAILABLE


def reachy_2_sdk_memory_add(text: str, namespace: str = "reachy_2_sdk") -> str:
    """Store a note in the OKTIMAS memory layer under the Reachy 2 SDK namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def reachy_2_sdk_memory_search(query: str, namespace: str = "reachy_2_sdk", k: int = 3) -> list:
    """Search OKTIMAS memory for Reachy 2 SDK notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def reachy_2_sdk_get_info() -> dict:
    """Return Reachy 2 SDK integration info for discovery/registry."""
    return {
        "name": "Reachy 2 SDK",
        "repo": "https://github.com/pollen-robotics/reachy2-sdk",
        "license": "unverified",
        "kind": "adapter",
        "available": _REACHY_2_SDK_AVAILABLE,
        "load_error": _REACHY_2_SDK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_reachy_2_sdk_available",
            "reachy_2_sdk_memory_add",
            "reachy_2_sdk_memory_search",
        ],
    }


__all__ = [
    "is_reachy_2_sdk_available",
    "reachy_2_sdk_memory_add",
    "reachy_2_sdk_memory_search",
    "reachy_2_sdk_get_info",
]

if _REACHY_2_SDK_AVAILABLE:
    _logger.info("Reachy 2 SDK adapter configured")
else:
    _logger.debug("Reachy 2 SDK adapter not configured")
