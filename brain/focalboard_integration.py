"""Focalboard integration for OKTIMAS.

Focalboard (unverified) [761] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mattermost-community/focalboard

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_FOCALBOARD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FOCALBOARD_ENDPOINT = _val
        break
_FOCALBOARD_AVAILABLE = bool(_FOCALBOARD_ENDPOINT)
_FOCALBOARD_IMPORT_ERROR = None if _FOCALBOARD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Focalboard adapter"
)


_logger = logging.getLogger("oktimas.focalboard")


def is_focalboard_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FOCALBOARD_AVAILABLE


def focalboard_memory_add(text: str, namespace: str = "focalboard") -> str:
    """Store a note in the OKTIMAS memory layer under the Focalboard namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def focalboard_memory_search(query: str, namespace: str = "focalboard", k: int = 3) -> list:
    """Search OKTIMAS memory for Focalboard notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def focalboard_get_info() -> dict:
    """Return Focalboard integration info for discovery/registry."""
    return {
        "name": "Focalboard",
        "repo": "https://github.com/mattermost-community/focalboard",
        "license": "unverified",
        "kind": "adapter",
        "available": _FOCALBOARD_AVAILABLE,
        "load_error": _FOCALBOARD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_focalboard_available",
            "focalboard_memory_add",
            "focalboard_memory_search",
        ],
    }


__all__ = [
    "is_focalboard_available",
    "focalboard_memory_add",
    "focalboard_memory_search",
    "focalboard_get_info",
]

if _FOCALBOARD_AVAILABLE:
    _logger.info("Focalboard adapter configured")
else:
    _logger.debug("Focalboard adapter not configured")
