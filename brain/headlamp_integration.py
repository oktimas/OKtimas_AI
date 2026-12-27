"""Headlamp integration for OKTIMAS.

Headlamp (unverified) [394] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kubernetes-sigs/headlamp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HEADLAMP_URL',)
_HEADLAMP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HEADLAMP_ENDPOINT = _val
        break
_HEADLAMP_AVAILABLE = bool(_HEADLAMP_ENDPOINT)
_HEADLAMP_IMPORT_ERROR = None if _HEADLAMP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Headlamp adapter"
)


_logger = logging.getLogger("oktimas.headlamp")


def is_headlamp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HEADLAMP_AVAILABLE


def headlamp_memory_add(text: str, namespace: str = "headlamp") -> str:
    """Store a note in the OKTIMAS memory layer under the Headlamp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def headlamp_memory_search(query: str, namespace: str = "headlamp", k: int = 3) -> list:
    """Search OKTIMAS memory for Headlamp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def headlamp_get_info() -> dict:
    """Return Headlamp integration info for discovery/registry."""
    return {
        "name": "Headlamp",
        "repo": "https://github.com/kubernetes-sigs/headlamp",
        "license": "unverified",
        "kind": "adapter",
        "available": _HEADLAMP_AVAILABLE,
        "load_error": _HEADLAMP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_headlamp_available",
            "headlamp_memory_add",
            "headlamp_memory_search",
        ],
    }


__all__ = [
    "is_headlamp_available",
    "headlamp_memory_add",
    "headlamp_memory_search",
    "headlamp_get_info",
]

if _HEADLAMP_AVAILABLE:
    _logger.info("Headlamp adapter configured")
else:
    _logger.debug("Headlamp adapter not configured")
