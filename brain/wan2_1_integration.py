"""Wan2.1 integration for OKTIMAS.

Wan2.1 (unverified) [918] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Wan-Video/Wan2.1

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_WAN2_1_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WAN2_1_ENDPOINT = _val
        break
_WAN2_1_AVAILABLE = bool(_WAN2_1_ENDPOINT)
_WAN2_1_IMPORT_ERROR = None if _WAN2_1_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Wan2.1 adapter"
)


_logger = logging.getLogger("oktimas.wan2_1")


def is_wan2_1_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WAN2_1_AVAILABLE


def wan2_1_memory_add(text: str, namespace: str = "wan2_1") -> str:
    """Store a note in the OKTIMAS memory layer under the Wan2.1 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wan2_1_memory_search(query: str, namespace: str = "wan2_1", k: int = 3) -> list:
    """Search OKTIMAS memory for Wan2.1 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wan2_1_get_info() -> dict:
    """Return Wan2.1 integration info for discovery/registry."""
    return {
        "name": "Wan2.1",
        "repo": "https://github.com/Wan-Video/Wan2.1",
        "license": "unverified",
        "kind": "adapter",
        "available": _WAN2_1_AVAILABLE,
        "load_error": _WAN2_1_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wan2_1_available",
            "wan2_1_memory_add",
            "wan2_1_memory_search",
        ],
    }


__all__ = [
    "is_wan2_1_available",
    "wan2_1_memory_add",
    "wan2_1_memory_search",
    "wan2_1_get_info",
]

if _WAN2_1_AVAILABLE:
    _logger.info("Wan2.1 adapter configured")
else:
    _logger.debug("Wan2.1 adapter not configured")
