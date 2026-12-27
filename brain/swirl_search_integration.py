"""SWIRL Search integration for OKTIMAS.

SWIRL Search (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/swirlai/swirl-search

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SWIRL_SEARCH_URL',)
_SWIRL_SEARCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SWIRL_SEARCH_ENDPOINT = _val
        break
_SWIRL_SEARCH_AVAILABLE = bool(_SWIRL_SEARCH_ENDPOINT)
_SWIRL_SEARCH_IMPORT_ERROR = None if _SWIRL_SEARCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SWIRL Search adapter"
)


_logger = logging.getLogger("oktimas.swirl_search")


def is_swirl_search_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SWIRL_SEARCH_AVAILABLE


def swirl_search_memory_add(text: str, namespace: str = "swirl_search") -> str:
    """Store a note in the OKTIMAS memory layer under the SWIRL Search namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def swirl_search_memory_search(query: str, namespace: str = "swirl_search", k: int = 3) -> list:
    """Search OKTIMAS memory for SWIRL Search notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def swirl_search_get_info() -> dict:
    """Return SWIRL Search integration info for discovery/registry."""
    return {
        "name": "SWIRL Search",
        "repo": "https://github.com/swirlai/swirl-search",
        "license": "unverified",
        "kind": "adapter",
        "available": _SWIRL_SEARCH_AVAILABLE,
        "load_error": _SWIRL_SEARCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_swirl_search_available",
            "swirl_search_memory_add",
            "swirl_search_memory_search",
        ],
    }


__all__ = [
    "is_swirl_search_available",
    "swirl_search_memory_add",
    "swirl_search_memory_search",
    "swirl_search_get_info",
]

if _SWIRL_SEARCH_AVAILABLE:
    _logger.info("SWIRL Search adapter configured")
else:
    _logger.debug("SWIRL Search adapter not configured")
