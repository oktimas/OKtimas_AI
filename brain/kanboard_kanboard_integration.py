"""kanboard/kanboard integration for OKTIMAS.

kanboard/kanboard (license unverified) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kanboard/kanboard

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KANBOARD_KANBOARD_URL',)
_KANBOARD_KANBOARD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KANBOARD_KANBOARD_ENDPOINT = _val
        break
_KANBOARD_KANBOARD_AVAILABLE = bool(_KANBOARD_KANBOARD_ENDPOINT)
_KANBOARD_KANBOARD_IMPORT_ERROR = None if _KANBOARD_KANBOARD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the kanboard/kanboard adapter"
)


_logger = logging.getLogger("oktimas.kanboard_kanboard")


def is_kanboard_kanboard_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KANBOARD_KANBOARD_AVAILABLE


def kanboard_kanboard_memory_add(text: str, namespace: str = "kanboard_kanboard") -> str:
    """Store a note in the OKTIMAS memory layer under the kanboard/kanboard namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kanboard_kanboard_memory_search(query: str, namespace: str = "kanboard_kanboard", k: int = 3) -> list:
    """Search OKTIMAS memory for kanboard/kanboard notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kanboard_kanboard_get_info() -> dict:
    """Return kanboard/kanboard integration info for discovery/registry."""
    return {
        "name": "kanboard/kanboard",
        "repo": "https://github.com/kanboard/kanboard",
        "license": "unverified",
        "kind": "adapter",
        "available": _KANBOARD_KANBOARD_AVAILABLE,
        "load_error": _KANBOARD_KANBOARD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kanboard_kanboard_available",
            "kanboard_kanboard_memory_add",
            "kanboard_kanboard_memory_search",
        ],
    }


__all__ = [
    "is_kanboard_kanboard_available",
    "kanboard_kanboard_memory_add",
    "kanboard_kanboard_memory_search",
    "kanboard_kanboard_get_info",
]

if _KANBOARD_KANBOARD_AVAILABLE:
    _logger.info("kanboard/kanboard adapter configured")
else:
    _logger.debug("kanboard/kanboard adapter not configured")
