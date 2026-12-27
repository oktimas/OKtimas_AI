"""wekan/wekan integration for OKTIMAS.

wekan/wekan (license unverified) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wekan/wekan

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WEKAN_WEKAN_URL',)
_WEKAN_WEKAN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WEKAN_WEKAN_ENDPOINT = _val
        break
_WEKAN_WEKAN_AVAILABLE = bool(_WEKAN_WEKAN_ENDPOINT)
_WEKAN_WEKAN_IMPORT_ERROR = None if _WEKAN_WEKAN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the wekan/wekan adapter"
)


_logger = logging.getLogger("oktimas.wekan_wekan")


def is_wekan_wekan_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WEKAN_WEKAN_AVAILABLE


def wekan_wekan_memory_add(text: str, namespace: str = "wekan_wekan") -> str:
    """Store a note in the OKTIMAS memory layer under the wekan/wekan namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wekan_wekan_memory_search(query: str, namespace: str = "wekan_wekan", k: int = 3) -> list:
    """Search OKTIMAS memory for wekan/wekan notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wekan_wekan_get_info() -> dict:
    """Return wekan/wekan integration info for discovery/registry."""
    return {
        "name": "wekan/wekan",
        "repo": "https://github.com/wekan/wekan",
        "license": "unverified",
        "kind": "adapter",
        "available": _WEKAN_WEKAN_AVAILABLE,
        "load_error": _WEKAN_WEKAN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wekan_wekan_available",
            "wekan_wekan_memory_add",
            "wekan_wekan_memory_search",
        ],
    }


__all__ = [
    "is_wekan_wekan_available",
    "wekan_wekan_memory_add",
    "wekan_wekan_memory_search",
    "wekan_wekan_get_info",
]

if _WEKAN_WEKAN_AVAILABLE:
    _logger.info("wekan/wekan adapter configured")
else:
    _logger.debug("wekan/wekan adapter not configured")
