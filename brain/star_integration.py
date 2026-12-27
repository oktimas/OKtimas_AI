"""STAR integration for OKTIMAS.

STAR (unverified) [1014] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/alexdobin/STAR

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_STAR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STAR_ENDPOINT = _val
        break
_STAR_AVAILABLE = bool(_STAR_ENDPOINT)
_STAR_IMPORT_ERROR = None if _STAR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the STAR adapter"
)


_logger = logging.getLogger("oktimas.star")


def is_star_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STAR_AVAILABLE


def star_memory_add(text: str, namespace: str = "star") -> str:
    """Store a note in the OKTIMAS memory layer under the STAR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def star_memory_search(query: str, namespace: str = "star", k: int = 3) -> list:
    """Search OKTIMAS memory for STAR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def star_get_info() -> dict:
    """Return STAR integration info for discovery/registry."""
    return {
        "name": "STAR",
        "repo": "https://github.com/alexdobin/STAR",
        "license": "unverified",
        "kind": "adapter",
        "available": _STAR_AVAILABLE,
        "load_error": _STAR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_star_available",
            "star_memory_add",
            "star_memory_search",
        ],
    }


__all__ = [
    "is_star_available",
    "star_memory_add",
    "star_memory_search",
    "star_get_info",
]

if _STAR_AVAILABLE:
    _logger.info("STAR adapter configured")
else:
    _logger.debug("STAR adapter not configured")
