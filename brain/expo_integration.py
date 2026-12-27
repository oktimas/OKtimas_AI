"""Expo integration for OKTIMAS.

Expo (unverified) [525] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/expo/expo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_EXPO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EXPO_ENDPOINT = _val
        break
_EXPO_AVAILABLE = bool(_EXPO_ENDPOINT)
_EXPO_IMPORT_ERROR = None if _EXPO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Expo adapter"
)


_logger = logging.getLogger("oktimas.expo")


def is_expo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EXPO_AVAILABLE


def expo_memory_add(text: str, namespace: str = "expo") -> str:
    """Store a note in the OKTIMAS memory layer under the Expo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def expo_memory_search(query: str, namespace: str = "expo", k: int = 3) -> list:
    """Search OKTIMAS memory for Expo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def expo_get_info() -> dict:
    """Return Expo integration info for discovery/registry."""
    return {
        "name": "Expo",
        "repo": "https://github.com/expo/expo",
        "license": "unverified",
        "kind": "adapter",
        "available": _EXPO_AVAILABLE,
        "load_error": _EXPO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_expo_available",
            "expo_memory_add",
            "expo_memory_search",
        ],
    }


__all__ = [
    "is_expo_available",
    "expo_memory_add",
    "expo_memory_search",
    "expo_get_info",
]

if _EXPO_AVAILABLE:
    _logger.info("Expo adapter configured")
else:
    _logger.debug("Expo adapter not configured")
