"""Bagisto integration for OKTIMAS.

Bagisto (unverified) [632] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bagisto/bagisto

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_BAGISTO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BAGISTO_ENDPOINT = _val
        break
_BAGISTO_AVAILABLE = bool(_BAGISTO_ENDPOINT)
_BAGISTO_IMPORT_ERROR = None if _BAGISTO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Bagisto adapter"
)


_logger = logging.getLogger("oktimas.bagisto")


def is_bagisto_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BAGISTO_AVAILABLE


def bagisto_memory_add(text: str, namespace: str = "bagisto") -> str:
    """Store a note in the OKTIMAS memory layer under the Bagisto namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bagisto_memory_search(query: str, namespace: str = "bagisto", k: int = 3) -> list:
    """Search OKTIMAS memory for Bagisto notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bagisto_get_info() -> dict:
    """Return Bagisto integration info for discovery/registry."""
    return {
        "name": "Bagisto",
        "repo": "https://github.com/bagisto/bagisto",
        "license": "unverified",
        "kind": "adapter",
        "available": _BAGISTO_AVAILABLE,
        "load_error": _BAGISTO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bagisto_available",
            "bagisto_memory_add",
            "bagisto_memory_search",
        ],
    }


__all__ = [
    "is_bagisto_available",
    "bagisto_memory_add",
    "bagisto_memory_search",
    "bagisto_get_info",
]

if _BAGISTO_AVAILABLE:
    _logger.info("Bagisto adapter configured")
else:
    _logger.debug("Bagisto adapter not configured")
