"""Hammerspoon integration for OKTIMAS.

Hammerspoon (unverified) [70] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Hammerspoon/hammerspoon

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HAMMERSPOON_URL',)
_HAMMERSPOON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HAMMERSPOON_ENDPOINT = _val
        break
_HAMMERSPOON_AVAILABLE = bool(_HAMMERSPOON_ENDPOINT)
_HAMMERSPOON_IMPORT_ERROR = None if _HAMMERSPOON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Hammerspoon adapter"
)


_logger = logging.getLogger("oktimas.hammerspoon")


def is_hammerspoon_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HAMMERSPOON_AVAILABLE


def hammerspoon_memory_add(text: str, namespace: str = "hammerspoon") -> str:
    """Store a note in the OKTIMAS memory layer under the Hammerspoon namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hammerspoon_memory_search(query: str, namespace: str = "hammerspoon", k: int = 3) -> list:
    """Search OKTIMAS memory for Hammerspoon notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hammerspoon_get_info() -> dict:
    """Return Hammerspoon integration info for discovery/registry."""
    return {
        "name": "Hammerspoon",
        "repo": "https://github.com/Hammerspoon/hammerspoon",
        "license": "unverified",
        "kind": "adapter",
        "available": _HAMMERSPOON_AVAILABLE,
        "load_error": _HAMMERSPOON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hammerspoon_available",
            "hammerspoon_memory_add",
            "hammerspoon_memory_search",
        ],
    }


__all__ = [
    "is_hammerspoon_available",
    "hammerspoon_memory_add",
    "hammerspoon_memory_search",
    "hammerspoon_get_info",
]

if _HAMMERSPOON_AVAILABLE:
    _logger.info("Hammerspoon adapter configured")
else:
    _logger.debug("Hammerspoon adapter not configured")
