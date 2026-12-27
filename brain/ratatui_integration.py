"""ratatui integration for OKTIMAS.

ratatui (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ratatui/ratatui

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RATATUI_URL',)
_RATATUI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RATATUI_ENDPOINT = _val
        break
_RATATUI_AVAILABLE = bool(_RATATUI_ENDPOINT)
_RATATUI_IMPORT_ERROR = None if _RATATUI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ratatui adapter"
)


_logger = logging.getLogger("oktimas.ratatui")


def is_ratatui_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RATATUI_AVAILABLE


def ratatui_memory_add(text: str, namespace: str = "ratatui") -> str:
    """Store a note in the OKTIMAS memory layer under the ratatui namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ratatui_memory_search(query: str, namespace: str = "ratatui", k: int = 3) -> list:
    """Search OKTIMAS memory for ratatui notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ratatui_get_info() -> dict:
    """Return ratatui integration info for discovery/registry."""
    return {
        "name": "ratatui",
        "repo": "https://github.com/ratatui/ratatui",
        "license": "unverified",
        "kind": "adapter",
        "available": _RATATUI_AVAILABLE,
        "load_error": _RATATUI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ratatui_available",
            "ratatui_memory_add",
            "ratatui_memory_search",
        ],
    }


__all__ = [
    "is_ratatui_available",
    "ratatui_memory_add",
    "ratatui_memory_search",
    "ratatui_get_info",
]

if _RATATUI_AVAILABLE:
    _logger.info("ratatui adapter configured")
else:
    _logger.debug("ratatui adapter not configured")
