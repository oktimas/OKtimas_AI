"""yeti-platform/yeti integration for OKTIMAS.

yeti-platform/yeti (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/yeti-platform/yeti

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('YETI_PLATFORM_YETI_URL',)
_YETI_PLATFORM_YETI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _YETI_PLATFORM_YETI_ENDPOINT = _val
        break
_YETI_PLATFORM_YETI_AVAILABLE = bool(_YETI_PLATFORM_YETI_ENDPOINT)
_YETI_PLATFORM_YETI_IMPORT_ERROR = None if _YETI_PLATFORM_YETI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the yeti-platform/yeti adapter"
)


_logger = logging.getLogger("oktimas.yeti_platform_yeti")


def is_yeti_platform_yeti_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _YETI_PLATFORM_YETI_AVAILABLE


def yeti_platform_yeti_memory_add(text: str, namespace: str = "yeti_platform_yeti") -> str:
    """Store a note in the OKTIMAS memory layer under the yeti-platform/yeti namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def yeti_platform_yeti_memory_search(query: str, namespace: str = "yeti_platform_yeti", k: int = 3) -> list:
    """Search OKTIMAS memory for yeti-platform/yeti notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def yeti_platform_yeti_get_info() -> dict:
    """Return yeti-platform/yeti integration info for discovery/registry."""
    return {
        "name": "yeti-platform/yeti",
        "repo": "https://github.com/yeti-platform/yeti",
        "license": "unverified",
        "kind": "adapter",
        "available": _YETI_PLATFORM_YETI_AVAILABLE,
        "load_error": _YETI_PLATFORM_YETI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_yeti_platform_yeti_available",
            "yeti_platform_yeti_memory_add",
            "yeti_platform_yeti_memory_search",
        ],
    }


__all__ = [
    "is_yeti_platform_yeti_available",
    "yeti_platform_yeti_memory_add",
    "yeti_platform_yeti_memory_search",
    "yeti_platform_yeti_get_info",
]

if _YETI_PLATFORM_YETI_AVAILABLE:
    _logger.info("yeti-platform/yeti adapter configured")
else:
    _logger.debug("yeti-platform/yeti adapter not configured")
