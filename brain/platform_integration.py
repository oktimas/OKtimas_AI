"""Huly integration for OKTIMAS.

Huly (unverified) [764] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hcengineering/platform

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_PLATFORM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PLATFORM_ENDPOINT = _val
        break
_PLATFORM_AVAILABLE = bool(_PLATFORM_ENDPOINT)
_PLATFORM_IMPORT_ERROR = None if _PLATFORM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Huly adapter"
)


_logger = logging.getLogger("oktimas.platform")


def is_platform_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PLATFORM_AVAILABLE


def platform_memory_add(text: str, namespace: str = "platform") -> str:
    """Store a note in the OKTIMAS memory layer under the Huly namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def platform_memory_search(query: str, namespace: str = "platform", k: int = 3) -> list:
    """Search OKTIMAS memory for Huly notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def platform_get_info() -> dict:
    """Return Huly integration info for discovery/registry."""
    return {
        "name": "Huly",
        "repo": "https://github.com/hcengineering/platform",
        "license": "unverified",
        "kind": "adapter",
        "available": _PLATFORM_AVAILABLE,
        "load_error": _PLATFORM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_platform_available",
            "platform_memory_add",
            "platform_memory_search",
        ],
    }


__all__ = [
    "is_platform_available",
    "platform_memory_add",
    "platform_memory_search",
    "platform_get_info",
]

if _PLATFORM_AVAILABLE:
    _logger.info("Huly adapter configured")
else:
    _logger.debug("Huly adapter not configured")
