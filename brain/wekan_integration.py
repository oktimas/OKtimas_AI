"""WeKan integration for OKTIMAS.

WeKan (unverified) [762] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wekan/wekan

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_WEKAN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WEKAN_ENDPOINT = _val
        break
_WEKAN_AVAILABLE = bool(_WEKAN_ENDPOINT)
_WEKAN_IMPORT_ERROR = None if _WEKAN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the WeKan adapter"
)


_logger = logging.getLogger("oktimas.wekan")


def is_wekan_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WEKAN_AVAILABLE


def wekan_memory_add(text: str, namespace: str = "wekan") -> str:
    """Store a note in the OKTIMAS memory layer under the WeKan namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wekan_memory_search(query: str, namespace: str = "wekan", k: int = 3) -> list:
    """Search OKTIMAS memory for WeKan notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wekan_get_info() -> dict:
    """Return WeKan integration info for discovery/registry."""
    return {
        "name": "WeKan",
        "repo": "https://github.com/wekan/wekan",
        "license": "unverified",
        "kind": "adapter",
        "available": _WEKAN_AVAILABLE,
        "load_error": _WEKAN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wekan_available",
            "wekan_memory_add",
            "wekan_memory_search",
        ],
    }


__all__ = [
    "is_wekan_available",
    "wekan_memory_add",
    "wekan_memory_search",
    "wekan_get_info",
]

if _WEKAN_AVAILABLE:
    _logger.info("WeKan adapter configured")
else:
    _logger.debug("WeKan adapter not configured")
