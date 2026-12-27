"""Horilla integration for OKTIMAS.

Horilla (unverified) [768] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/horilla/horilla-hr

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_HORILLA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HORILLA_ENDPOINT = _val
        break
_HORILLA_AVAILABLE = bool(_HORILLA_ENDPOINT)
_HORILLA_IMPORT_ERROR = None if _HORILLA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Horilla adapter"
)


_logger = logging.getLogger("oktimas.horilla")


def is_horilla_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HORILLA_AVAILABLE


def horilla_memory_add(text: str, namespace: str = "horilla") -> str:
    """Store a note in the OKTIMAS memory layer under the Horilla namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def horilla_memory_search(query: str, namespace: str = "horilla", k: int = 3) -> list:
    """Search OKTIMAS memory for Horilla notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def horilla_get_info() -> dict:
    """Return Horilla integration info for discovery/registry."""
    return {
        "name": "Horilla",
        "repo": "https://github.com/horilla/horilla-hr",
        "license": "unverified",
        "kind": "adapter",
        "available": _HORILLA_AVAILABLE,
        "load_error": _HORILLA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_horilla_available",
            "horilla_memory_add",
            "horilla_memory_search",
        ],
    }


__all__ = [
    "is_horilla_available",
    "horilla_memory_add",
    "horilla_memory_search",
    "horilla_get_info",
]

if _HORILLA_AVAILABLE:
    _logger.info("Horilla adapter configured")
else:
    _logger.debug("Horilla adapter not configured")
