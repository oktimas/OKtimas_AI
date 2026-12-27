"""Extism integration for OKTIMAS.

Extism (unverified) [369] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/extism/extism

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EXTISM_URL',)
_EXTISM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EXTISM_ENDPOINT = _val
        break
_EXTISM_AVAILABLE = bool(_EXTISM_ENDPOINT)
_EXTISM_IMPORT_ERROR = None if _EXTISM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Extism adapter"
)


_logger = logging.getLogger("oktimas.extism")


def is_extism_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EXTISM_AVAILABLE


def extism_memory_add(text: str, namespace: str = "extism") -> str:
    """Store a note in the OKTIMAS memory layer under the Extism namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def extism_memory_search(query: str, namespace: str = "extism", k: int = 3) -> list:
    """Search OKTIMAS memory for Extism notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def extism_get_info() -> dict:
    """Return Extism integration info for discovery/registry."""
    return {
        "name": "Extism",
        "repo": "https://github.com/extism/extism",
        "license": "unverified",
        "kind": "adapter",
        "available": _EXTISM_AVAILABLE,
        "load_error": _EXTISM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_extism_available",
            "extism_memory_add",
            "extism_memory_search",
        ],
    }


__all__ = [
    "is_extism_available",
    "extism_memory_add",
    "extism_memory_search",
    "extism_get_info",
]

if _EXTISM_AVAILABLE:
    _logger.info("Extism adapter configured")
else:
    _logger.debug("Extism adapter not configured")
