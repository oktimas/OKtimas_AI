"""Deep SORT integration for OKTIMAS.

Deep SORT (unverified) [141] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nwojke/deep_sort

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DEEP_SORT_URL',)
_DEEP_SORT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEEP_SORT_ENDPOINT = _val
        break
_DEEP_SORT_AVAILABLE = bool(_DEEP_SORT_ENDPOINT)
_DEEP_SORT_IMPORT_ERROR = None if _DEEP_SORT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Deep SORT adapter"
)


_logger = logging.getLogger("oktimas.deep_sort")


def is_deep_sort_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEEP_SORT_AVAILABLE


def deep_sort_memory_add(text: str, namespace: str = "deep_sort") -> str:
    """Store a note in the OKTIMAS memory layer under the Deep SORT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deep_sort_memory_search(query: str, namespace: str = "deep_sort", k: int = 3) -> list:
    """Search OKTIMAS memory for Deep SORT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deep_sort_get_info() -> dict:
    """Return Deep SORT integration info for discovery/registry."""
    return {
        "name": "Deep SORT",
        "repo": "https://github.com/nwojke/deep_sort",
        "license": "unverified",
        "kind": "adapter",
        "available": _DEEP_SORT_AVAILABLE,
        "load_error": _DEEP_SORT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_deep_sort_available",
            "deep_sort_memory_add",
            "deep_sort_memory_search",
        ],
    }


__all__ = [
    "is_deep_sort_available",
    "deep_sort_memory_add",
    "deep_sort_memory_search",
    "deep_sort_get_info",
]

if _DEEP_SORT_AVAILABLE:
    _logger.info("Deep SORT adapter configured")
else:
    _logger.debug("Deep SORT adapter not configured")
