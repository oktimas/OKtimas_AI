"""TAP integration for OKTIMAS.

TAP (unverified) [474] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/RICommunity/TAP

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TAP_URL',)
_TAP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TAP_ENDPOINT = _val
        break
_TAP_AVAILABLE = bool(_TAP_ENDPOINT)
_TAP_IMPORT_ERROR = None if _TAP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TAP adapter"
)


_logger = logging.getLogger("oktimas.tap")


def is_tap_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TAP_AVAILABLE


def tap_memory_add(text: str, namespace: str = "tap") -> str:
    """Store a note in the OKTIMAS memory layer under the TAP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tap_memory_search(query: str, namespace: str = "tap", k: int = 3) -> list:
    """Search OKTIMAS memory for TAP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tap_get_info() -> dict:
    """Return TAP integration info for discovery/registry."""
    return {
        "name": "TAP",
        "repo": "https://github.com/RICommunity/TAP",
        "license": "unverified",
        "kind": "adapter",
        "available": _TAP_AVAILABLE,
        "load_error": _TAP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tap_available",
            "tap_memory_add",
            "tap_memory_search",
        ],
    }


__all__ = [
    "is_tap_available",
    "tap_memory_add",
    "tap_memory_search",
    "tap_get_info",
]

if _TAP_AVAILABLE:
    _logger.info("TAP adapter configured")
else:
    _logger.debug("TAP adapter not configured")
