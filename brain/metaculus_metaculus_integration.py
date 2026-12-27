"""Metaculus/metaculus integration for OKTIMAS.

Metaculus/metaculus (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Metaculus/metaculus

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('METACULUS_METACULUS_URL',)
_METACULUS_METACULUS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _METACULUS_METACULUS_ENDPOINT = _val
        break
_METACULUS_METACULUS_AVAILABLE = bool(_METACULUS_METACULUS_ENDPOINT)
_METACULUS_METACULUS_IMPORT_ERROR = None if _METACULUS_METACULUS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Metaculus/metaculus adapter"
)


_logger = logging.getLogger("oktimas.metaculus_metaculus")


def is_metaculus_metaculus_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _METACULUS_METACULUS_AVAILABLE


def metaculus_metaculus_memory_add(text: str, namespace: str = "metaculus_metaculus") -> str:
    """Store a note in the OKTIMAS memory layer under the Metaculus/metaculus namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def metaculus_metaculus_memory_search(query: str, namespace: str = "metaculus_metaculus", k: int = 3) -> list:
    """Search OKTIMAS memory for Metaculus/metaculus notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def metaculus_metaculus_get_info() -> dict:
    """Return Metaculus/metaculus integration info for discovery/registry."""
    return {
        "name": "Metaculus/metaculus",
        "repo": "https://github.com/Metaculus/metaculus",
        "license": "unverified",
        "kind": "adapter",
        "available": _METACULUS_METACULUS_AVAILABLE,
        "load_error": _METACULUS_METACULUS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_metaculus_metaculus_available",
            "metaculus_metaculus_memory_add",
            "metaculus_metaculus_memory_search",
        ],
    }


__all__ = [
    "is_metaculus_metaculus_available",
    "metaculus_metaculus_memory_add",
    "metaculus_metaculus_memory_search",
    "metaculus_metaculus_get_info",
]

if _METACULUS_METACULUS_AVAILABLE:
    _logger.info("Metaculus/metaculus adapter configured")
else:
    _logger.debug("Metaculus/metaculus adapter not configured")
