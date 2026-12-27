"""Ghost Data integration for OKTIMAS.

Ghost Data (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openclaw-mcp-vps/ghost-newsletter-analytics-enhancer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GHOST_DATA_URL',)
_GHOST_DATA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GHOST_DATA_ENDPOINT = _val
        break
_GHOST_DATA_AVAILABLE = bool(_GHOST_DATA_ENDPOINT)
_GHOST_DATA_IMPORT_ERROR = None if _GHOST_DATA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Ghost Data adapter"
)


_logger = logging.getLogger("oktimas.ghost_data")


def is_ghost_data_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GHOST_DATA_AVAILABLE


def ghost_data_memory_add(text: str, namespace: str = "ghost_data") -> str:
    """Store a note in the OKTIMAS memory layer under the Ghost Data namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ghost_data_memory_search(query: str, namespace: str = "ghost_data", k: int = 3) -> list:
    """Search OKTIMAS memory for Ghost Data notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ghost_data_get_info() -> dict:
    """Return Ghost Data integration info for discovery/registry."""
    return {
        "name": "Ghost Data",
        "repo": "https://github.com/openclaw-mcp-vps/ghost-newsletter-analytics-enhancer",
        "license": "unverified",
        "kind": "adapter",
        "available": _GHOST_DATA_AVAILABLE,
        "load_error": _GHOST_DATA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ghost_data_available",
            "ghost_data_memory_add",
            "ghost_data_memory_search",
        ],
    }


__all__ = [
    "is_ghost_data_available",
    "ghost_data_memory_add",
    "ghost_data_memory_search",
    "ghost_data_get_info",
]

if _GHOST_DATA_AVAILABLE:
    _logger.info("Ghost Data adapter configured")
else:
    _logger.debug("Ghost Data adapter not configured")
