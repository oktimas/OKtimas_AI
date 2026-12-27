"""distilly integration for OKTIMAS.

distilly (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/titanwings/distilly

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DISTILLY_URL',)
_DISTILLY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DISTILLY_ENDPOINT = _val
        break
_DISTILLY_AVAILABLE = bool(_DISTILLY_ENDPOINT)
_DISTILLY_IMPORT_ERROR = None if _DISTILLY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the distilly adapter"
)


_logger = logging.getLogger("oktimas.distilly")


def is_distilly_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DISTILLY_AVAILABLE


def distilly_memory_add(text: str, namespace: str = "distilly") -> str:
    """Store a note in the OKTIMAS memory layer under the distilly namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def distilly_memory_search(query: str, namespace: str = "distilly", k: int = 3) -> list:
    """Search OKTIMAS memory for distilly notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def distilly_get_info() -> dict:
    """Return distilly integration info for discovery/registry."""
    return {
        "name": "distilly",
        "repo": "https://github.com/titanwings/distilly",
        "license": "unverified",
        "kind": "adapter",
        "available": _DISTILLY_AVAILABLE,
        "load_error": _DISTILLY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_distilly_available",
            "distilly_memory_add",
            "distilly_memory_search",
        ],
    }


__all__ = [
    "is_distilly_available",
    "distilly_memory_add",
    "distilly_memory_search",
    "distilly_get_info",
]

if _DISTILLY_AVAILABLE:
    _logger.info("distilly adapter configured")
else:
    _logger.debug("distilly adapter not configured")
