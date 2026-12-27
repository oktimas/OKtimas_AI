"""xdotool integration for OKTIMAS.

xdotool (unverified) [45] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jordansissel/xdotool

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('XDOTOOL_URL',)
_XDOTOOL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _XDOTOOL_ENDPOINT = _val
        break
_XDOTOOL_AVAILABLE = bool(_XDOTOOL_ENDPOINT)
_XDOTOOL_IMPORT_ERROR = None if _XDOTOOL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the xdotool adapter"
)


_logger = logging.getLogger("oktimas.xdotool")


def is_xdotool_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _XDOTOOL_AVAILABLE


def xdotool_memory_add(text: str, namespace: str = "xdotool") -> str:
    """Store a note in the OKTIMAS memory layer under the xdotool namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def xdotool_memory_search(query: str, namespace: str = "xdotool", k: int = 3) -> list:
    """Search OKTIMAS memory for xdotool notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def xdotool_get_info() -> dict:
    """Return xdotool integration info for discovery/registry."""
    return {
        "name": "xdotool",
        "repo": "https://github.com/jordansissel/xdotool",
        "license": "unverified",
        "kind": "adapter",
        "available": _XDOTOOL_AVAILABLE,
        "load_error": _XDOTOOL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_xdotool_available",
            "xdotool_memory_add",
            "xdotool_memory_search",
        ],
    }


__all__ = [
    "is_xdotool_available",
    "xdotool_memory_add",
    "xdotool_memory_search",
    "xdotool_get_info",
]

if _XDOTOOL_AVAILABLE:
    _logger.info("xdotool adapter configured")
else:
    _logger.debug("xdotool adapter not configured")
