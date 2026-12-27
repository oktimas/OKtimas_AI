"""SuperSuit integration for OKTIMAS.

SuperSuit (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/farama-foundation/supersuit

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SUPERSUIT_URL',)
_SUPERSUIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SUPERSUIT_ENDPOINT = _val
        break
_SUPERSUIT_AVAILABLE = bool(_SUPERSUIT_ENDPOINT)
_SUPERSUIT_IMPORT_ERROR = None if _SUPERSUIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SuperSuit adapter"
)


_logger = logging.getLogger("oktimas.supersuit")


def is_supersuit_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SUPERSUIT_AVAILABLE


def supersuit_memory_add(text: str, namespace: str = "supersuit") -> str:
    """Store a note in the OKTIMAS memory layer under the SuperSuit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def supersuit_memory_search(query: str, namespace: str = "supersuit", k: int = 3) -> list:
    """Search OKTIMAS memory for SuperSuit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def supersuit_get_info() -> dict:
    """Return SuperSuit integration info for discovery/registry."""
    return {
        "name": "SuperSuit",
        "repo": "https://github.com/farama-foundation/supersuit",
        "license": "unverified",
        "kind": "adapter",
        "available": _SUPERSUIT_AVAILABLE,
        "load_error": _SUPERSUIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_supersuit_available",
            "supersuit_memory_add",
            "supersuit_memory_search",
        ],
    }


__all__ = [
    "is_supersuit_available",
    "supersuit_memory_add",
    "supersuit_memory_search",
    "supersuit_get_info",
]

if _SUPERSUIT_AVAILABLE:
    _logger.info("SuperSuit adapter configured")
else:
    _logger.debug("SuperSuit adapter not configured")
