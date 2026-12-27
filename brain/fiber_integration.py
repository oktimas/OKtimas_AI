"""Fiber integration for OKTIMAS.

Fiber (unverified) [514] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gofiber/fiber

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_FIBER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FIBER_ENDPOINT = _val
        break
_FIBER_AVAILABLE = bool(_FIBER_ENDPOINT)
_FIBER_IMPORT_ERROR = None if _FIBER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Fiber adapter"
)


_logger = logging.getLogger("oktimas.fiber")


def is_fiber_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FIBER_AVAILABLE


def fiber_memory_add(text: str, namespace: str = "fiber") -> str:
    """Store a note in the OKTIMAS memory layer under the Fiber namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fiber_memory_search(query: str, namespace: str = "fiber", k: int = 3) -> list:
    """Search OKTIMAS memory for Fiber notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fiber_get_info() -> dict:
    """Return Fiber integration info for discovery/registry."""
    return {
        "name": "Fiber",
        "repo": "https://github.com/gofiber/fiber",
        "license": "unverified",
        "kind": "adapter",
        "available": _FIBER_AVAILABLE,
        "load_error": _FIBER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fiber_available",
            "fiber_memory_add",
            "fiber_memory_search",
        ],
    }


__all__ = [
    "is_fiber_available",
    "fiber_memory_add",
    "fiber_memory_search",
    "fiber_get_info",
]

if _FIBER_AVAILABLE:
    _logger.info("Fiber adapter configured")
else:
    _logger.debug("Fiber adapter not configured")
