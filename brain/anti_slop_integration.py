"""anti-slop integration for OKTIMAS.

anti-slop (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/miqdadbadjuber/anti-slop

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ANTI_SLOP_URL',)
_ANTI_SLOP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ANTI_SLOP_ENDPOINT = _val
        break
_ANTI_SLOP_AVAILABLE = bool(_ANTI_SLOP_ENDPOINT)
_ANTI_SLOP_IMPORT_ERROR = None if _ANTI_SLOP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the anti-slop adapter"
)


_logger = logging.getLogger("oktimas.anti_slop")


def is_anti_slop_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ANTI_SLOP_AVAILABLE


def anti_slop_memory_add(text: str, namespace: str = "anti_slop") -> str:
    """Store a note in the OKTIMAS memory layer under the anti-slop namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def anti_slop_memory_search(query: str, namespace: str = "anti_slop", k: int = 3) -> list:
    """Search OKTIMAS memory for anti-slop notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def anti_slop_get_info() -> dict:
    """Return anti-slop integration info for discovery/registry."""
    return {
        "name": "anti-slop",
        "repo": "https://github.com/miqdadbadjuber/anti-slop",
        "license": "unverified",
        "kind": "adapter",
        "available": _ANTI_SLOP_AVAILABLE,
        "load_error": _ANTI_SLOP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_anti_slop_available",
            "anti_slop_memory_add",
            "anti_slop_memory_search",
        ],
    }


__all__ = [
    "is_anti_slop_available",
    "anti_slop_memory_add",
    "anti_slop_memory_search",
    "anti_slop_get_info",
]

if _ANTI_SLOP_AVAILABLE:
    _logger.info("anti-slop adapter configured")
else:
    _logger.debug("anti-slop adapter not configured")
