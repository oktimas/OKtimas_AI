"""Leviathan integration for OKTIMAS.

Leviathan (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/utkusen/leviathan

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LEVIATHAN_URL',)
_LEVIATHAN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LEVIATHAN_ENDPOINT = _val
        break
_LEVIATHAN_AVAILABLE = bool(_LEVIATHAN_ENDPOINT)
_LEVIATHAN_IMPORT_ERROR = None if _LEVIATHAN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Leviathan adapter"
)


_logger = logging.getLogger("oktimas.leviathan")


def is_leviathan_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LEVIATHAN_AVAILABLE


def leviathan_memory_add(text: str, namespace: str = "leviathan") -> str:
    """Store a note in the OKTIMAS memory layer under the Leviathan namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def leviathan_memory_search(query: str, namespace: str = "leviathan", k: int = 3) -> list:
    """Search OKTIMAS memory for Leviathan notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def leviathan_get_info() -> dict:
    """Return Leviathan integration info for discovery/registry."""
    return {
        "name": "Leviathan",
        "repo": "https://github.com/utkusen/leviathan",
        "license": "unverified",
        "kind": "adapter",
        "available": _LEVIATHAN_AVAILABLE,
        "load_error": _LEVIATHAN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_leviathan_available",
            "leviathan_memory_add",
            "leviathan_memory_search",
        ],
    }


__all__ = [
    "is_leviathan_available",
    "leviathan_memory_add",
    "leviathan_memory_search",
    "leviathan_get_info",
]

if _LEVIATHAN_AVAILABLE:
    _logger.info("Leviathan adapter configured")
else:
    _logger.debug("Leviathan adapter not configured")
