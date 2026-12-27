"""bottom integration for OKTIMAS.

bottom (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ClementTsang/bottom

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BOTTOM_URL',)
_BOTTOM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BOTTOM_ENDPOINT = _val
        break
_BOTTOM_AVAILABLE = bool(_BOTTOM_ENDPOINT)
_BOTTOM_IMPORT_ERROR = None if _BOTTOM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bottom adapter"
)


_logger = logging.getLogger("oktimas.bottom")


def is_bottom_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BOTTOM_AVAILABLE


def bottom_memory_add(text: str, namespace: str = "bottom") -> str:
    """Store a note in the OKTIMAS memory layer under the bottom namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bottom_memory_search(query: str, namespace: str = "bottom", k: int = 3) -> list:
    """Search OKTIMAS memory for bottom notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bottom_get_info() -> dict:
    """Return bottom integration info for discovery/registry."""
    return {
        "name": "bottom",
        "repo": "https://github.com/ClementTsang/bottom",
        "license": "unverified",
        "kind": "adapter",
        "available": _BOTTOM_AVAILABLE,
        "load_error": _BOTTOM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bottom_available",
            "bottom_memory_add",
            "bottom_memory_search",
        ],
    }


__all__ = [
    "is_bottom_available",
    "bottom_memory_add",
    "bottom_memory_search",
    "bottom_get_info",
]

if _BOTTOM_AVAILABLE:
    _logger.info("bottom adapter configured")
else:
    _logger.debug("bottom adapter not configured")
