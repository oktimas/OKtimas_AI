"""Roamies integration for OKTIMAS.

Roamies (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/KenKaiii/Roamies

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ROAMIES_URL',)
_ROAMIES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ROAMIES_ENDPOINT = _val
        break
_ROAMIES_AVAILABLE = bool(_ROAMIES_ENDPOINT)
_ROAMIES_IMPORT_ERROR = None if _ROAMIES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Roamies adapter"
)


_logger = logging.getLogger("oktimas.roamies")


def is_roamies_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ROAMIES_AVAILABLE


def roamies_memory_add(text: str, namespace: str = "roamies") -> str:
    """Store a note in the OKTIMAS memory layer under the Roamies namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def roamies_memory_search(query: str, namespace: str = "roamies", k: int = 3) -> list:
    """Search OKTIMAS memory for Roamies notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def roamies_get_info() -> dict:
    """Return Roamies integration info for discovery/registry."""
    return {
        "name": "Roamies",
        "repo": "https://github.com/KenKaiii/Roamies",
        "license": "unverified",
        "kind": "adapter",
        "available": _ROAMIES_AVAILABLE,
        "load_error": _ROAMIES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_roamies_available",
            "roamies_memory_add",
            "roamies_memory_search",
        ],
    }


__all__ = [
    "is_roamies_available",
    "roamies_memory_add",
    "roamies_memory_search",
    "roamies_get_info",
]

if _ROAMIES_AVAILABLE:
    _logger.info("Roamies adapter configured")
else:
    _logger.debug("Roamies adapter not configured")
