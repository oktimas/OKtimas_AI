"""Wan2.2 integration for OKTIMAS.

Wan2.2 (unverified) [567] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Wan-Video/Wan2.2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WAN2_2_URL',)
_WAN2_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WAN2_2_ENDPOINT = _val
        break
_WAN2_2_AVAILABLE = bool(_WAN2_2_ENDPOINT)
_WAN2_2_IMPORT_ERROR = None if _WAN2_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Wan2.2 adapter"
)


_logger = logging.getLogger("oktimas.wan2_2")


def is_wan2_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WAN2_2_AVAILABLE


def wan2_2_memory_add(text: str, namespace: str = "wan2_2") -> str:
    """Store a note in the OKTIMAS memory layer under the Wan2.2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wan2_2_memory_search(query: str, namespace: str = "wan2_2", k: int = 3) -> list:
    """Search OKTIMAS memory for Wan2.2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wan2_2_get_info() -> dict:
    """Return Wan2.2 integration info for discovery/registry."""
    return {
        "name": "Wan2.2",
        "repo": "https://github.com/Wan-Video/Wan2.2",
        "license": "unverified",
        "kind": "adapter",
        "available": _WAN2_2_AVAILABLE,
        "load_error": _WAN2_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wan2_2_available",
            "wan2_2_memory_add",
            "wan2_2_memory_search",
        ],
    }


__all__ = [
    "is_wan2_2_available",
    "wan2_2_memory_add",
    "wan2_2_memory_search",
    "wan2_2_get_info",
]

if _WAN2_2_AVAILABLE:
    _logger.info("Wan2.2 adapter configured")
else:
    _logger.debug("Wan2.2 adapter not configured")
