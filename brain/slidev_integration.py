"""slidev integration for OKTIMAS.

slidev (unverified) [1336] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/slidevjs/slidev

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SLIDEV_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SLIDEV_ENDPOINT = _val
        break
_SLIDEV_AVAILABLE = bool(_SLIDEV_ENDPOINT)
_SLIDEV_IMPORT_ERROR = None if _SLIDEV_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the slidev adapter"
)


_logger = logging.getLogger("oktimas.slidev")


def is_slidev_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SLIDEV_AVAILABLE


def slidev_memory_add(text: str, namespace: str = "slidev") -> str:
    """Store a note in the OKTIMAS memory layer under the slidev namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def slidev_memory_search(query: str, namespace: str = "slidev", k: int = 3) -> list:
    """Search OKTIMAS memory for slidev notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def slidev_get_info() -> dict:
    """Return slidev integration info for discovery/registry."""
    return {
        "name": "slidev",
        "repo": "https://github.com/slidevjs/slidev",
        "license": "unverified",
        "kind": "adapter",
        "available": _SLIDEV_AVAILABLE,
        "load_error": _SLIDEV_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_slidev_available",
            "slidev_memory_add",
            "slidev_memory_search",
        ],
    }


__all__ = [
    "is_slidev_available",
    "slidev_memory_add",
    "slidev_memory_search",
    "slidev_get_info",
]

if _SLIDEV_AVAILABLE:
    _logger.info("slidev adapter configured")
else:
    _logger.debug("slidev adapter not configured")
