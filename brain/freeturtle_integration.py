"""FreeTurtle integration for OKTIMAS.

FreeTurtle (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mtple/FreeTurtle

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FREETURTLE_URL',)
_FREETURTLE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FREETURTLE_ENDPOINT = _val
        break
_FREETURTLE_AVAILABLE = bool(_FREETURTLE_ENDPOINT)
_FREETURTLE_IMPORT_ERROR = None if _FREETURTLE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the FreeTurtle adapter"
)


_logger = logging.getLogger("oktimas.freeturtle")


def is_freeturtle_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FREETURTLE_AVAILABLE


def freeturtle_memory_add(text: str, namespace: str = "freeturtle") -> str:
    """Store a note in the OKTIMAS memory layer under the FreeTurtle namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def freeturtle_memory_search(query: str, namespace: str = "freeturtle", k: int = 3) -> list:
    """Search OKTIMAS memory for FreeTurtle notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def freeturtle_get_info() -> dict:
    """Return FreeTurtle integration info for discovery/registry."""
    return {
        "name": "FreeTurtle",
        "repo": "https://github.com/mtple/FreeTurtle",
        "license": "unverified",
        "kind": "adapter",
        "available": _FREETURTLE_AVAILABLE,
        "load_error": _FREETURTLE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_freeturtle_available",
            "freeturtle_memory_add",
            "freeturtle_memory_search",
        ],
    }


__all__ = [
    "is_freeturtle_available",
    "freeturtle_memory_add",
    "freeturtle_memory_search",
    "freeturtle_get_info",
]

if _FREETURTLE_AVAILABLE:
    _logger.info("FreeTurtle adapter configured")
else:
    _logger.debug("FreeTurtle adapter not configured")
