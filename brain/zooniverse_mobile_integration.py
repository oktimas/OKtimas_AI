"""zooniverse/mobile integration for OKTIMAS.

zooniverse/mobile (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zooniverse/mobile

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ZOONIVERSE_MOBILE_URL',)
_ZOONIVERSE_MOBILE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZOONIVERSE_MOBILE_ENDPOINT = _val
        break
_ZOONIVERSE_MOBILE_AVAILABLE = bool(_ZOONIVERSE_MOBILE_ENDPOINT)
_ZOONIVERSE_MOBILE_IMPORT_ERROR = None if _ZOONIVERSE_MOBILE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the zooniverse/mobile adapter"
)


_logger = logging.getLogger("oktimas.zooniverse_mobile")


def is_zooniverse_mobile_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZOONIVERSE_MOBILE_AVAILABLE


def zooniverse_mobile_memory_add(text: str, namespace: str = "zooniverse_mobile") -> str:
    """Store a note in the OKTIMAS memory layer under the zooniverse/mobile namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zooniverse_mobile_memory_search(query: str, namespace: str = "zooniverse_mobile", k: int = 3) -> list:
    """Search OKTIMAS memory for zooniverse/mobile notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zooniverse_mobile_get_info() -> dict:
    """Return zooniverse/mobile integration info for discovery/registry."""
    return {
        "name": "zooniverse/mobile",
        "repo": "https://github.com/zooniverse/mobile",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZOONIVERSE_MOBILE_AVAILABLE,
        "load_error": _ZOONIVERSE_MOBILE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zooniverse_mobile_available",
            "zooniverse_mobile_memory_add",
            "zooniverse_mobile_memory_search",
        ],
    }


__all__ = [
    "is_zooniverse_mobile_available",
    "zooniverse_mobile_memory_add",
    "zooniverse_mobile_memory_search",
    "zooniverse_mobile_get_info",
]

if _ZOONIVERSE_MOBILE_AVAILABLE:
    _logger.info("zooniverse/mobile adapter configured")
else:
    _logger.debug("zooniverse/mobile adapter not configured")
