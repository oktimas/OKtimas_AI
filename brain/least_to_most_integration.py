"""Least-to-Most integration for OKTIMAS.

Least-to-Most (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zavelinski/least-to-most

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LEAST_TO_MOST_URL',)
_LEAST_TO_MOST_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LEAST_TO_MOST_ENDPOINT = _val
        break
_LEAST_TO_MOST_AVAILABLE = bool(_LEAST_TO_MOST_ENDPOINT)
_LEAST_TO_MOST_IMPORT_ERROR = None if _LEAST_TO_MOST_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Least-to-Most adapter"
)


_logger = logging.getLogger("oktimas.least_to_most")


def is_least_to_most_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LEAST_TO_MOST_AVAILABLE


def least_to_most_memory_add(text: str, namespace: str = "least_to_most") -> str:
    """Store a note in the OKTIMAS memory layer under the Least-to-Most namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def least_to_most_memory_search(query: str, namespace: str = "least_to_most", k: int = 3) -> list:
    """Search OKTIMAS memory for Least-to-Most notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def least_to_most_get_info() -> dict:
    """Return Least-to-Most integration info for discovery/registry."""
    return {
        "name": "Least-to-Most",
        "repo": "https://github.com/zavelinski/least-to-most",
        "license": "unverified",
        "kind": "adapter",
        "available": _LEAST_TO_MOST_AVAILABLE,
        "load_error": _LEAST_TO_MOST_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_least_to_most_available",
            "least_to_most_memory_add",
            "least_to_most_memory_search",
        ],
    }


__all__ = [
    "is_least_to_most_available",
    "least_to_most_memory_add",
    "least_to_most_memory_search",
    "least_to_most_get_info",
]

if _LEAST_TO_MOST_AVAILABLE:
    _logger.info("Least-to-Most adapter configured")
else:
    _logger.debug("Least-to-Most adapter not configured")
