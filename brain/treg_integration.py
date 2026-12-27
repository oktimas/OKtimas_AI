"""treg integration for OKTIMAS.

treg (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/superdesigndev/treg

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TREG_URL',)
_TREG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TREG_ENDPOINT = _val
        break
_TREG_AVAILABLE = bool(_TREG_ENDPOINT)
_TREG_IMPORT_ERROR = None if _TREG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the treg adapter"
)


_logger = logging.getLogger("oktimas.treg")


def is_treg_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TREG_AVAILABLE


def treg_memory_add(text: str, namespace: str = "treg") -> str:
    """Store a note in the OKTIMAS memory layer under the treg namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def treg_memory_search(query: str, namespace: str = "treg", k: int = 3) -> list:
    """Search OKTIMAS memory for treg notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def treg_get_info() -> dict:
    """Return treg integration info for discovery/registry."""
    return {
        "name": "treg",
        "repo": "https://github.com/superdesigndev/treg",
        "license": "unverified",
        "kind": "adapter",
        "available": _TREG_AVAILABLE,
        "load_error": _TREG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_treg_available",
            "treg_memory_add",
            "treg_memory_search",
        ],
    }


__all__ = [
    "is_treg_available",
    "treg_memory_add",
    "treg_memory_search",
    "treg_get_info",
]

if _TREG_AVAILABLE:
    _logger.info("treg adapter configured")
else:
    _logger.debug("treg adapter not configured")
