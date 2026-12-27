"""wgcloud integration for OKTIMAS.

wgcloud (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tianshiyeben/wgcloud

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WGCLOUD_URL',)
_WGCLOUD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WGCLOUD_ENDPOINT = _val
        break
_WGCLOUD_AVAILABLE = bool(_WGCLOUD_ENDPOINT)
_WGCLOUD_IMPORT_ERROR = None if _WGCLOUD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the wgcloud adapter"
)


_logger = logging.getLogger("oktimas.wgcloud")


def is_wgcloud_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WGCLOUD_AVAILABLE


def wgcloud_memory_add(text: str, namespace: str = "wgcloud") -> str:
    """Store a note in the OKTIMAS memory layer under the wgcloud namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wgcloud_memory_search(query: str, namespace: str = "wgcloud", k: int = 3) -> list:
    """Search OKTIMAS memory for wgcloud notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wgcloud_get_info() -> dict:
    """Return wgcloud integration info for discovery/registry."""
    return {
        "name": "wgcloud",
        "repo": "https://github.com/tianshiyeben/wgcloud",
        "license": "unverified",
        "kind": "adapter",
        "available": _WGCLOUD_AVAILABLE,
        "load_error": _WGCLOUD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wgcloud_available",
            "wgcloud_memory_add",
            "wgcloud_memory_search",
        ],
    }


__all__ = [
    "is_wgcloud_available",
    "wgcloud_memory_add",
    "wgcloud_memory_search",
    "wgcloud_get_info",
]

if _WGCLOUD_AVAILABLE:
    _logger.info("wgcloud adapter configured")
else:
    _logger.debug("wgcloud adapter not configured")
