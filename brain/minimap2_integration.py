"""minimap2 integration for OKTIMAS.

minimap2 (unverified) [1013] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lh3/minimap2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MINIMAP2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MINIMAP2_ENDPOINT = _val
        break
_MINIMAP2_AVAILABLE = bool(_MINIMAP2_ENDPOINT)
_MINIMAP2_IMPORT_ERROR = None if _MINIMAP2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the minimap2 adapter"
)


_logger = logging.getLogger("oktimas.minimap2")


def is_minimap2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MINIMAP2_AVAILABLE


def minimap2_memory_add(text: str, namespace: str = "minimap2") -> str:
    """Store a note in the OKTIMAS memory layer under the minimap2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def minimap2_memory_search(query: str, namespace: str = "minimap2", k: int = 3) -> list:
    """Search OKTIMAS memory for minimap2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def minimap2_get_info() -> dict:
    """Return minimap2 integration info for discovery/registry."""
    return {
        "name": "minimap2",
        "repo": "https://github.com/lh3/minimap2",
        "license": "unverified",
        "kind": "adapter",
        "available": _MINIMAP2_AVAILABLE,
        "load_error": _MINIMAP2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_minimap2_available",
            "minimap2_memory_add",
            "minimap2_memory_search",
        ],
    }


__all__ = [
    "is_minimap2_available",
    "minimap2_memory_add",
    "minimap2_memory_search",
    "minimap2_get_info",
]

if _MINIMAP2_AVAILABLE:
    _logger.info("minimap2 adapter configured")
else:
    _logger.debug("minimap2 adapter not configured")
