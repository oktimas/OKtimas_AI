"""frontend-slides integration for OKTIMAS.

frontend-slides (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zarazhangrui/frontend-slides

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FRONTEND_SLIDES_URL',)
_FRONTEND_SLIDES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FRONTEND_SLIDES_ENDPOINT = _val
        break
_FRONTEND_SLIDES_AVAILABLE = bool(_FRONTEND_SLIDES_ENDPOINT)
_FRONTEND_SLIDES_IMPORT_ERROR = None if _FRONTEND_SLIDES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the frontend-slides adapter"
)


_logger = logging.getLogger("oktimas.frontend_slides")


def is_frontend_slides_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FRONTEND_SLIDES_AVAILABLE


def frontend_slides_memory_add(text: str, namespace: str = "frontend_slides") -> str:
    """Store a note in the OKTIMAS memory layer under the frontend-slides namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def frontend_slides_memory_search(query: str, namespace: str = "frontend_slides", k: int = 3) -> list:
    """Search OKTIMAS memory for frontend-slides notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def frontend_slides_get_info() -> dict:
    """Return frontend-slides integration info for discovery/registry."""
    return {
        "name": "frontend-slides",
        "repo": "https://github.com/zarazhangrui/frontend-slides",
        "license": "unverified",
        "kind": "adapter",
        "available": _FRONTEND_SLIDES_AVAILABLE,
        "load_error": _FRONTEND_SLIDES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_frontend_slides_available",
            "frontend_slides_memory_add",
            "frontend_slides_memory_search",
        ],
    }


__all__ = [
    "is_frontend_slides_available",
    "frontend_slides_memory_add",
    "frontend_slides_memory_search",
    "frontend_slides_get_info",
]

if _FRONTEND_SLIDES_AVAILABLE:
    _logger.info("frontend-slides adapter configured")
else:
    _logger.debug("frontend-slides adapter not configured")
