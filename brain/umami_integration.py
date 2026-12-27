"""Umami integration for OKTIMAS.

Umami (unverified) [732] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/umami-software/umami

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_UMAMI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UMAMI_ENDPOINT = _val
        break
_UMAMI_AVAILABLE = bool(_UMAMI_ENDPOINT)
_UMAMI_IMPORT_ERROR = None if _UMAMI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Umami adapter"
)


_logger = logging.getLogger("oktimas.umami")


def is_umami_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UMAMI_AVAILABLE


def umami_memory_add(text: str, namespace: str = "umami") -> str:
    """Store a note in the OKTIMAS memory layer under the Umami namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def umami_memory_search(query: str, namespace: str = "umami", k: int = 3) -> list:
    """Search OKTIMAS memory for Umami notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def umami_get_info() -> dict:
    """Return Umami integration info for discovery/registry."""
    return {
        "name": "Umami",
        "repo": "https://github.com/umami-software/umami",
        "license": "unverified",
        "kind": "adapter",
        "available": _UMAMI_AVAILABLE,
        "load_error": _UMAMI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_umami_available",
            "umami_memory_add",
            "umami_memory_search",
        ],
    }


__all__ = [
    "is_umami_available",
    "umami_memory_add",
    "umami_memory_search",
    "umami_get_info",
]

if _UMAMI_AVAILABLE:
    _logger.info("Umami adapter configured")
else:
    _logger.debug("Umami adapter not configured")
