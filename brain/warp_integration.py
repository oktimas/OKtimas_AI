"""warp integration for OKTIMAS.

warp (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/warpdotdev/warp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WARP_URL',)
_WARP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WARP_ENDPOINT = _val
        break
_WARP_AVAILABLE = bool(_WARP_ENDPOINT)
_WARP_IMPORT_ERROR = None if _WARP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the warp adapter"
)


_logger = logging.getLogger("oktimas.warp")


def is_warp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WARP_AVAILABLE


def warp_memory_add(text: str, namespace: str = "warp") -> str:
    """Store a note in the OKTIMAS memory layer under the warp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def warp_memory_search(query: str, namespace: str = "warp", k: int = 3) -> list:
    """Search OKTIMAS memory for warp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def warp_get_info() -> dict:
    """Return warp integration info for discovery/registry."""
    return {
        "name": "warp",
        "repo": "https://github.com/warpdotdev/warp",
        "license": "unverified",
        "kind": "adapter",
        "available": _WARP_AVAILABLE,
        "load_error": _WARP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_warp_available",
            "warp_memory_add",
            "warp_memory_search",
        ],
    }


__all__ = [
    "is_warp_available",
    "warp_memory_add",
    "warp_memory_search",
    "warp_get_info",
]

if _WARP_AVAILABLE:
    _logger.info("warp adapter configured")
else:
    _logger.debug("warp adapter not configured")
