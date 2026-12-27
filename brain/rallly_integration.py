"""Rallly integration for OKTIMAS.

Rallly (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lukevella/rallly

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RALLLY_URL',)
_RALLLY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RALLLY_ENDPOINT = _val
        break
_RALLLY_AVAILABLE = bool(_RALLLY_ENDPOINT)
_RALLLY_IMPORT_ERROR = None if _RALLLY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Rallly adapter"
)


_logger = logging.getLogger("oktimas.rallly")


def is_rallly_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RALLLY_AVAILABLE


def rallly_memory_add(text: str, namespace: str = "rallly") -> str:
    """Store a note in the OKTIMAS memory layer under the Rallly namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rallly_memory_search(query: str, namespace: str = "rallly", k: int = 3) -> list:
    """Search OKTIMAS memory for Rallly notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rallly_get_info() -> dict:
    """Return Rallly integration info for discovery/registry."""
    return {
        "name": "Rallly",
        "repo": "https://github.com/lukevella/rallly",
        "license": "unverified",
        "kind": "adapter",
        "available": _RALLLY_AVAILABLE,
        "load_error": _RALLLY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rallly_available",
            "rallly_memory_add",
            "rallly_memory_search",
        ],
    }


__all__ = [
    "is_rallly_available",
    "rallly_memory_add",
    "rallly_memory_search",
    "rallly_get_info",
]

if _RALLLY_AVAILABLE:
    _logger.info("Rallly adapter configured")
else:
    _logger.debug("Rallly adapter not configured")
