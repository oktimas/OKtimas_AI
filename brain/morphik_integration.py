"""Morphik integration for OKTIMAS.

Morphik (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/morphik-org/morphik-core

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MORPHIK_URL',)
_MORPHIK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MORPHIK_ENDPOINT = _val
        break
_MORPHIK_AVAILABLE = bool(_MORPHIK_ENDPOINT)
_MORPHIK_IMPORT_ERROR = None if _MORPHIK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Morphik adapter"
)


_logger = logging.getLogger("oktimas.morphik")


def is_morphik_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MORPHIK_AVAILABLE


def morphik_memory_add(text: str, namespace: str = "morphik") -> str:
    """Store a note in the OKTIMAS memory layer under the Morphik namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def morphik_memory_search(query: str, namespace: str = "morphik", k: int = 3) -> list:
    """Search OKTIMAS memory for Morphik notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def morphik_get_info() -> dict:
    """Return Morphik integration info for discovery/registry."""
    return {
        "name": "Morphik",
        "repo": "https://github.com/morphik-org/morphik-core",
        "license": "unverified",
        "kind": "adapter",
        "available": _MORPHIK_AVAILABLE,
        "load_error": _MORPHIK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_morphik_available",
            "morphik_memory_add",
            "morphik_memory_search",
        ],
    }


__all__ = [
    "is_morphik_available",
    "morphik_memory_add",
    "morphik_memory_search",
    "morphik_get_info",
]

if _MORPHIK_AVAILABLE:
    _logger.info("Morphik adapter configured")
else:
    _logger.debug("Morphik adapter not configured")
