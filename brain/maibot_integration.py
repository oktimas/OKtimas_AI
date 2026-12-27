"""MaiBot integration for OKTIMAS.

MaiBot (GPL-3.0) [61] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Mai-with-u/MaiBot

License: GPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MAIBOT_URL',)
_MAIBOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MAIBOT_ENDPOINT = _val
        break
_MAIBOT_AVAILABLE = bool(_MAIBOT_ENDPOINT)
_MAIBOT_IMPORT_ERROR = None if _MAIBOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MaiBot adapter"
)


_logger = logging.getLogger("oktimas.maibot")


def is_maibot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MAIBOT_AVAILABLE


def maibot_memory_add(text: str, namespace: str = "maibot") -> str:
    """Store a note in the OKTIMAS memory layer under the MaiBot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def maibot_memory_search(query: str, namespace: str = "maibot", k: int = 3) -> list:
    """Search OKTIMAS memory for MaiBot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def maibot_get_info() -> dict:
    """Return MaiBot integration info for discovery/registry."""
    return {
        "name": "MaiBot",
        "repo": "https://github.com/Mai-with-u/MaiBot",
        "license": "GPL-3.0",
        "kind": "adapter",
        "available": _MAIBOT_AVAILABLE,
        "load_error": _MAIBOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_maibot_available",
            "maibot_memory_add",
            "maibot_memory_search",
        ],
    }


__all__ = [
    "is_maibot_available",
    "maibot_memory_add",
    "maibot_memory_search",
    "maibot_get_info",
]

if _MAIBOT_AVAILABLE:
    _logger.info("MaiBot adapter configured")
else:
    _logger.debug("MaiBot adapter not configured")
