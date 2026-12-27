"""bookwyrm-social/bookwyrm integration for OKTIMAS.

bookwyrm-social/bookwyrm (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bookwyrm-social/bookwyrm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BOOKWYRM_SOCIAL_BOOKWYRM_URL',)
_BOOKWYRM_SOCIAL_BOOKWYRM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BOOKWYRM_SOCIAL_BOOKWYRM_ENDPOINT = _val
        break
_BOOKWYRM_SOCIAL_BOOKWYRM_AVAILABLE = bool(_BOOKWYRM_SOCIAL_BOOKWYRM_ENDPOINT)
_BOOKWYRM_SOCIAL_BOOKWYRM_IMPORT_ERROR = None if _BOOKWYRM_SOCIAL_BOOKWYRM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bookwyrm-social/bookwyrm adapter"
)


_logger = logging.getLogger("oktimas.bookwyrm_social_bookwyrm")


def is_bookwyrm_social_bookwyrm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BOOKWYRM_SOCIAL_BOOKWYRM_AVAILABLE


def bookwyrm_social_bookwyrm_memory_add(text: str, namespace: str = "bookwyrm_social_bookwyrm") -> str:
    """Store a note in the OKTIMAS memory layer under the bookwyrm-social/bookwyrm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bookwyrm_social_bookwyrm_memory_search(query: str, namespace: str = "bookwyrm_social_bookwyrm", k: int = 3) -> list:
    """Search OKTIMAS memory for bookwyrm-social/bookwyrm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bookwyrm_social_bookwyrm_get_info() -> dict:
    """Return bookwyrm-social/bookwyrm integration info for discovery/registry."""
    return {
        "name": "bookwyrm-social/bookwyrm",
        "repo": "https://github.com/bookwyrm-social/bookwyrm",
        "license": "unverified",
        "kind": "adapter",
        "available": _BOOKWYRM_SOCIAL_BOOKWYRM_AVAILABLE,
        "load_error": _BOOKWYRM_SOCIAL_BOOKWYRM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bookwyrm_social_bookwyrm_available",
            "bookwyrm_social_bookwyrm_memory_add",
            "bookwyrm_social_bookwyrm_memory_search",
        ],
    }


__all__ = [
    "is_bookwyrm_social_bookwyrm_available",
    "bookwyrm_social_bookwyrm_memory_add",
    "bookwyrm_social_bookwyrm_memory_search",
    "bookwyrm_social_bookwyrm_get_info",
]

if _BOOKWYRM_SOCIAL_BOOKWYRM_AVAILABLE:
    _logger.info("bookwyrm-social/bookwyrm adapter configured")
else:
    _logger.debug("bookwyrm-social/bookwyrm adapter not configured")
