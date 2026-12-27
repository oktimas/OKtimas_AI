"""VisualWebArena integration for OKTIMAS.

VisualWebArena (Apache-2.0) [B204] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/web-arena-x/visualwebarena

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VISUALWEBARENA_DIR',)
_VISUALWEBARENA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VISUALWEBARENA_ENDPOINT = _val
        break
_VISUALWEBARENA_AVAILABLE = bool(_VISUALWEBARENA_ENDPOINT)
_VISUALWEBARENA_IMPORT_ERROR = None if _VISUALWEBARENA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the VisualWebArena adapter"
)


_logger = logging.getLogger("oktimas.visualwebarena")


def is_visualwebarena_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VISUALWEBARENA_AVAILABLE


def visualwebarena_memory_add(text: str, namespace: str = "visualwebarena") -> str:
    """Store a note in the OKTIMAS memory layer under the VisualWebArena namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def visualwebarena_memory_search(query: str, namespace: str = "visualwebarena", k: int = 3) -> list:
    """Search OKTIMAS memory for VisualWebArena notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def visualwebarena_get_info() -> dict:
    """Return VisualWebArena integration info for discovery/registry."""
    return {
        "name": "VisualWebArena",
        "repo": "https://github.com/web-arena-x/visualwebarena",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _VISUALWEBARENA_AVAILABLE,
        "load_error": _VISUALWEBARENA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_visualwebarena_available",
            "visualwebarena_memory_add",
            "visualwebarena_memory_search",
        ],
    }


__all__ = [
    "is_visualwebarena_available",
    "visualwebarena_memory_add",
    "visualwebarena_memory_search",
    "visualwebarena_get_info",
]

if _VISUALWEBARENA_AVAILABLE:
    _logger.info("VisualWebArena adapter configured")
else:
    _logger.debug("VisualWebArena adapter not configured")
