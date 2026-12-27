"""Dolphin integration for OKTIMAS.

Dolphin (NOASSERTION) [45] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bytedance/Dolphin

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DOLPHIN_URL',)
_DOLPHIN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DOLPHIN_ENDPOINT = _val
        break
_DOLPHIN_AVAILABLE = bool(_DOLPHIN_ENDPOINT)
_DOLPHIN_IMPORT_ERROR = None if _DOLPHIN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Dolphin adapter"
)


_logger = logging.getLogger("oktimas.dolphin")


def is_dolphin_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DOLPHIN_AVAILABLE


def dolphin_memory_add(text: str, namespace: str = "dolphin") -> str:
    """Store a note in the OKTIMAS memory layer under the Dolphin namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dolphin_memory_search(query: str, namespace: str = "dolphin", k: int = 3) -> list:
    """Search OKTIMAS memory for Dolphin notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dolphin_get_info() -> dict:
    """Return Dolphin integration info for discovery/registry."""
    return {
        "name": "Dolphin",
        "repo": "https://github.com/bytedance/Dolphin",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _DOLPHIN_AVAILABLE,
        "load_error": _DOLPHIN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dolphin_available",
            "dolphin_memory_add",
            "dolphin_memory_search",
        ],
    }


__all__ = [
    "is_dolphin_available",
    "dolphin_memory_add",
    "dolphin_memory_search",
    "dolphin_get_info",
]

if _DOLPHIN_AVAILABLE:
    _logger.info("Dolphin adapter configured")
else:
    _logger.debug("Dolphin adapter not configured")
