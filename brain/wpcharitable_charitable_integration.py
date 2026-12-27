"""WPCharitable/Charitable integration for OKTIMAS.

WPCharitable/Charitable (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/WPCharitable/Charitable

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WPCHARITABLE_CHARITABLE_URL',)
_WPCHARITABLE_CHARITABLE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WPCHARITABLE_CHARITABLE_ENDPOINT = _val
        break
_WPCHARITABLE_CHARITABLE_AVAILABLE = bool(_WPCHARITABLE_CHARITABLE_ENDPOINT)
_WPCHARITABLE_CHARITABLE_IMPORT_ERROR = None if _WPCHARITABLE_CHARITABLE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the WPCharitable/Charitable adapter"
)


_logger = logging.getLogger("oktimas.wpcharitable_charitable")


def is_wpcharitable_charitable_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WPCHARITABLE_CHARITABLE_AVAILABLE


def wpcharitable_charitable_memory_add(text: str, namespace: str = "wpcharitable_charitable") -> str:
    """Store a note in the OKTIMAS memory layer under the WPCharitable/Charitable namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wpcharitable_charitable_memory_search(query: str, namespace: str = "wpcharitable_charitable", k: int = 3) -> list:
    """Search OKTIMAS memory for WPCharitable/Charitable notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wpcharitable_charitable_get_info() -> dict:
    """Return WPCharitable/Charitable integration info for discovery/registry."""
    return {
        "name": "WPCharitable/Charitable",
        "repo": "https://github.com/WPCharitable/Charitable",
        "license": "unverified",
        "kind": "adapter",
        "available": _WPCHARITABLE_CHARITABLE_AVAILABLE,
        "load_error": _WPCHARITABLE_CHARITABLE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wpcharitable_charitable_available",
            "wpcharitable_charitable_memory_add",
            "wpcharitable_charitable_memory_search",
        ],
    }


__all__ = [
    "is_wpcharitable_charitable_available",
    "wpcharitable_charitable_memory_add",
    "wpcharitable_charitable_memory_search",
    "wpcharitable_charitable_get_info",
]

if _WPCHARITABLE_CHARITABLE_AVAILABLE:
    _logger.info("WPCharitable/Charitable adapter configured")
else:
    _logger.debug("WPCharitable/Charitable adapter not configured")
