"""Superalgos integration for OKTIMAS.

Superalgos (unverified) [590] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Superalgos/Superalgos

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SUPERALGOS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SUPERALGOS_ENDPOINT = _val
        break
_SUPERALGOS_AVAILABLE = bool(_SUPERALGOS_ENDPOINT)
_SUPERALGOS_IMPORT_ERROR = None if _SUPERALGOS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Superalgos adapter"
)


_logger = logging.getLogger("oktimas.superalgos")


def is_superalgos_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SUPERALGOS_AVAILABLE


def superalgos_memory_add(text: str, namespace: str = "superalgos") -> str:
    """Store a note in the OKTIMAS memory layer under the Superalgos namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def superalgos_memory_search(query: str, namespace: str = "superalgos", k: int = 3) -> list:
    """Search OKTIMAS memory for Superalgos notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def superalgos_get_info() -> dict:
    """Return Superalgos integration info for discovery/registry."""
    return {
        "name": "Superalgos",
        "repo": "https://github.com/Superalgos/Superalgos",
        "license": "unverified",
        "kind": "adapter",
        "available": _SUPERALGOS_AVAILABLE,
        "load_error": _SUPERALGOS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_superalgos_available",
            "superalgos_memory_add",
            "superalgos_memory_search",
        ],
    }


__all__ = [
    "is_superalgos_available",
    "superalgos_memory_add",
    "superalgos_memory_search",
    "superalgos_get_info",
]

if _SUPERALGOS_AVAILABLE:
    _logger.info("Superalgos adapter configured")
else:
    _logger.debug("Superalgos adapter not configured")
