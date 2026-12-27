"""Discourse integration for OKTIMAS.

Discourse (unverified) [756] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/discourse/discourse

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DISCOURSE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DISCOURSE_ENDPOINT = _val
        break
_DISCOURSE_AVAILABLE = bool(_DISCOURSE_ENDPOINT)
_DISCOURSE_IMPORT_ERROR = None if _DISCOURSE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Discourse adapter"
)


_logger = logging.getLogger("oktimas.discourse")


def is_discourse_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DISCOURSE_AVAILABLE


def discourse_memory_add(text: str, namespace: str = "discourse") -> str:
    """Store a note in the OKTIMAS memory layer under the Discourse namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def discourse_memory_search(query: str, namespace: str = "discourse", k: int = 3) -> list:
    """Search OKTIMAS memory for Discourse notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def discourse_get_info() -> dict:
    """Return Discourse integration info for discovery/registry."""
    return {
        "name": "Discourse",
        "repo": "https://github.com/discourse/discourse",
        "license": "unverified",
        "kind": "adapter",
        "available": _DISCOURSE_AVAILABLE,
        "load_error": _DISCOURSE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_discourse_available",
            "discourse_memory_add",
            "discourse_memory_search",
        ],
    }


__all__ = [
    "is_discourse_available",
    "discourse_memory_add",
    "discourse_memory_search",
    "discourse_get_info",
]

if _DISCOURSE_AVAILABLE:
    _logger.info("Discourse adapter configured")
else:
    _logger.debug("Discourse adapter not configured")
