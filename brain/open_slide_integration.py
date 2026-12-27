"""open-slide integration for OKTIMAS.

open-slide (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/open-slide/open-slide

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPEN_SLIDE_URL',)
_OPEN_SLIDE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_SLIDE_ENDPOINT = _val
        break
_OPEN_SLIDE_AVAILABLE = bool(_OPEN_SLIDE_ENDPOINT)
_OPEN_SLIDE_IMPORT_ERROR = None if _OPEN_SLIDE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the open-slide adapter"
)


_logger = logging.getLogger("oktimas.open_slide")


def is_open_slide_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_SLIDE_AVAILABLE


def open_slide_memory_add(text: str, namespace: str = "open_slide") -> str:
    """Store a note in the OKTIMAS memory layer under the open-slide namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_slide_memory_search(query: str, namespace: str = "open_slide", k: int = 3) -> list:
    """Search OKTIMAS memory for open-slide notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_slide_get_info() -> dict:
    """Return open-slide integration info for discovery/registry."""
    return {
        "name": "open-slide",
        "repo": "https://github.com/open-slide/open-slide",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPEN_SLIDE_AVAILABLE,
        "load_error": _OPEN_SLIDE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_slide_available",
            "open_slide_memory_add",
            "open_slide_memory_search",
        ],
    }


__all__ = [
    "is_open_slide_available",
    "open_slide_memory_add",
    "open_slide_memory_search",
    "open_slide_get_info",
]

if _OPEN_SLIDE_AVAILABLE:
    _logger.info("open-slide adapter configured")
else:
    _logger.debug("open-slide adapter not configured")
