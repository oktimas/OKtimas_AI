"""Zonos integration for OKTIMAS.

Zonos (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zyphra/zonos

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ZONOS_URL',)
_ZONOS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZONOS_ENDPOINT = _val
        break
_ZONOS_AVAILABLE = bool(_ZONOS_ENDPOINT)
_ZONOS_IMPORT_ERROR = None if _ZONOS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Zonos adapter"
)


_logger = logging.getLogger("oktimas.zonos")


def is_zonos_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZONOS_AVAILABLE


def zonos_memory_add(text: str, namespace: str = "zonos") -> str:
    """Store a note in the OKTIMAS memory layer under the Zonos namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zonos_memory_search(query: str, namespace: str = "zonos", k: int = 3) -> list:
    """Search OKTIMAS memory for Zonos notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zonos_get_info() -> dict:
    """Return Zonos integration info for discovery/registry."""
    return {
        "name": "Zonos",
        "repo": "https://github.com/zyphra/zonos",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZONOS_AVAILABLE,
        "load_error": _ZONOS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zonos_available",
            "zonos_memory_add",
            "zonos_memory_search",
        ],
    }


__all__ = [
    "is_zonos_available",
    "zonos_memory_add",
    "zonos_memory_search",
    "zonos_get_info",
]

if _ZONOS_AVAILABLE:
    _logger.info("Zonos adapter configured")
else:
    _logger.debug("Zonos adapter not configured")
