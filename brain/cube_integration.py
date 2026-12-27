"""Cube integration for OKTIMAS.

Cube (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cube-js/cube

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CUBE_URL',)
_CUBE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CUBE_ENDPOINT = _val
        break
_CUBE_AVAILABLE = bool(_CUBE_ENDPOINT)
_CUBE_IMPORT_ERROR = None if _CUBE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Cube adapter"
)


_logger = logging.getLogger("oktimas.cube")


def is_cube_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CUBE_AVAILABLE


def cube_memory_add(text: str, namespace: str = "cube") -> str:
    """Store a note in the OKTIMAS memory layer under the Cube namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cube_memory_search(query: str, namespace: str = "cube", k: int = 3) -> list:
    """Search OKTIMAS memory for Cube notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cube_get_info() -> dict:
    """Return Cube integration info for discovery/registry."""
    return {
        "name": "Cube",
        "repo": "https://github.com/cube-js/cube",
        "license": "unverified",
        "kind": "adapter",
        "available": _CUBE_AVAILABLE,
        "load_error": _CUBE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cube_available",
            "cube_memory_add",
            "cube_memory_search",
        ],
    }


__all__ = [
    "is_cube_available",
    "cube_memory_add",
    "cube_memory_search",
    "cube_get_info",
]

if _CUBE_AVAILABLE:
    _logger.info("Cube adapter configured")
else:
    _logger.debug("Cube adapter not configured")
