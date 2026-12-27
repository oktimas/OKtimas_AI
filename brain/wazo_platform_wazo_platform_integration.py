"""wazo-platform/wazo-platform integration for OKTIMAS.

wazo-platform/wazo-platform (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wazo-platform/wazo-platform

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WAZO_PLATFORM_WAZO_PLATFORM_URL',)
_WAZO_PLATFORM_WAZO_PLATFORM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WAZO_PLATFORM_WAZO_PLATFORM_ENDPOINT = _val
        break
_WAZO_PLATFORM_WAZO_PLATFORM_AVAILABLE = bool(_WAZO_PLATFORM_WAZO_PLATFORM_ENDPOINT)
_WAZO_PLATFORM_WAZO_PLATFORM_IMPORT_ERROR = None if _WAZO_PLATFORM_WAZO_PLATFORM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the wazo-platform/wazo-platform adapter"
)


_logger = logging.getLogger("oktimas.wazo_platform_wazo_platform")


def is_wazo_platform_wazo_platform_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WAZO_PLATFORM_WAZO_PLATFORM_AVAILABLE


def wazo_platform_wazo_platform_memory_add(text: str, namespace: str = "wazo_platform_wazo_platform") -> str:
    """Store a note in the OKTIMAS memory layer under the wazo-platform/wazo-platform namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wazo_platform_wazo_platform_memory_search(query: str, namespace: str = "wazo_platform_wazo_platform", k: int = 3) -> list:
    """Search OKTIMAS memory for wazo-platform/wazo-platform notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wazo_platform_wazo_platform_get_info() -> dict:
    """Return wazo-platform/wazo-platform integration info for discovery/registry."""
    return {
        "name": "wazo-platform/wazo-platform",
        "repo": "https://github.com/wazo-platform/wazo-platform",
        "license": "unverified",
        "kind": "adapter",
        "available": _WAZO_PLATFORM_WAZO_PLATFORM_AVAILABLE,
        "load_error": _WAZO_PLATFORM_WAZO_PLATFORM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wazo_platform_wazo_platform_available",
            "wazo_platform_wazo_platform_memory_add",
            "wazo_platform_wazo_platform_memory_search",
        ],
    }


__all__ = [
    "is_wazo_platform_wazo_platform_available",
    "wazo_platform_wazo_platform_memory_add",
    "wazo_platform_wazo_platform_memory_search",
    "wazo_platform_wazo_platform_get_info",
]

if _WAZO_PLATFORM_WAZO_PLATFORM_AVAILABLE:
    _logger.info("wazo-platform/wazo-platform adapter configured")
else:
    _logger.debug("wazo-platform/wazo-platform adapter not configured")
