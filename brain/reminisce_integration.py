"""Reminisce integration for OKTIMAS.

Reminisce (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/azuzunaga/reminisce

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('REMINISCE_URL',)
_REMINISCE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REMINISCE_ENDPOINT = _val
        break
_REMINISCE_AVAILABLE = bool(_REMINISCE_ENDPOINT)
_REMINISCE_IMPORT_ERROR = None if _REMINISCE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Reminisce adapter"
)


_logger = logging.getLogger("oktimas.reminisce")


def is_reminisce_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REMINISCE_AVAILABLE


def reminisce_memory_add(text: str, namespace: str = "reminisce") -> str:
    """Store a note in the OKTIMAS memory layer under the Reminisce namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def reminisce_memory_search(query: str, namespace: str = "reminisce", k: int = 3) -> list:
    """Search OKTIMAS memory for Reminisce notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def reminisce_get_info() -> dict:
    """Return Reminisce integration info for discovery/registry."""
    return {
        "name": "Reminisce",
        "repo": "https://github.com/azuzunaga/reminisce",
        "license": "unverified",
        "kind": "adapter",
        "available": _REMINISCE_AVAILABLE,
        "load_error": _REMINISCE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_reminisce_available",
            "reminisce_memory_add",
            "reminisce_memory_search",
        ],
    }


__all__ = [
    "is_reminisce_available",
    "reminisce_memory_add",
    "reminisce_memory_search",
    "reminisce_get_info",
]

if _REMINISCE_AVAILABLE:
    _logger.info("Reminisce adapter configured")
else:
    _logger.debug("Reminisce adapter not configured")
