"""Remix integration for OKTIMAS.

Remix (unverified) [495] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/remix-run/remix

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_REMIX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REMIX_ENDPOINT = _val
        break
_REMIX_AVAILABLE = bool(_REMIX_ENDPOINT)
_REMIX_IMPORT_ERROR = None if _REMIX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Remix adapter"
)


_logger = logging.getLogger("oktimas.remix")


def is_remix_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REMIX_AVAILABLE


def remix_memory_add(text: str, namespace: str = "remix") -> str:
    """Store a note in the OKTIMAS memory layer under the Remix namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def remix_memory_search(query: str, namespace: str = "remix", k: int = 3) -> list:
    """Search OKTIMAS memory for Remix notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def remix_get_info() -> dict:
    """Return Remix integration info for discovery/registry."""
    return {
        "name": "Remix",
        "repo": "https://github.com/remix-run/remix",
        "license": "unverified",
        "kind": "adapter",
        "available": _REMIX_AVAILABLE,
        "load_error": _REMIX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_remix_available",
            "remix_memory_add",
            "remix_memory_search",
        ],
    }


__all__ = [
    "is_remix_available",
    "remix_memory_add",
    "remix_memory_search",
    "remix_get_info",
]

if _REMIX_AVAILABLE:
    _logger.info("Remix adapter configured")
else:
    _logger.debug("Remix adapter not configured")
