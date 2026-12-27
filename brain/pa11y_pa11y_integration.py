"""pa11y/pa11y integration for OKTIMAS.

pa11y/pa11y (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pa11y/pa11y

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PA11Y_PA11Y_URL',)
_PA11Y_PA11Y_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PA11Y_PA11Y_ENDPOINT = _val
        break
_PA11Y_PA11Y_AVAILABLE = bool(_PA11Y_PA11Y_ENDPOINT)
_PA11Y_PA11Y_IMPORT_ERROR = None if _PA11Y_PA11Y_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pa11y/pa11y adapter"
)


_logger = logging.getLogger("oktimas.pa11y_pa11y")


def is_pa11y_pa11y_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PA11Y_PA11Y_AVAILABLE


def pa11y_pa11y_memory_add(text: str, namespace: str = "pa11y_pa11y") -> str:
    """Store a note in the OKTIMAS memory layer under the pa11y/pa11y namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pa11y_pa11y_memory_search(query: str, namespace: str = "pa11y_pa11y", k: int = 3) -> list:
    """Search OKTIMAS memory for pa11y/pa11y notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pa11y_pa11y_get_info() -> dict:
    """Return pa11y/pa11y integration info for discovery/registry."""
    return {
        "name": "pa11y/pa11y",
        "repo": "https://github.com/pa11y/pa11y",
        "license": "unverified",
        "kind": "adapter",
        "available": _PA11Y_PA11Y_AVAILABLE,
        "load_error": _PA11Y_PA11Y_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pa11y_pa11y_available",
            "pa11y_pa11y_memory_add",
            "pa11y_pa11y_memory_search",
        ],
    }


__all__ = [
    "is_pa11y_pa11y_available",
    "pa11y_pa11y_memory_add",
    "pa11y_pa11y_memory_search",
    "pa11y_pa11y_get_info",
]

if _PA11Y_PA11Y_AVAILABLE:
    _logger.info("pa11y/pa11y adapter configured")
else:
    _logger.debug("pa11y/pa11y adapter not configured")
