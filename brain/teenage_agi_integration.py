"""Teenage AGI integration for OKTIMAS.

Teenage AGI (MIT) [73] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/seanpixel/Teenage-AGI

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TEENAGE_AGI_URL',)
_TEENAGE_AGI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TEENAGE_AGI_ENDPOINT = _val
        break
_TEENAGE_AGI_AVAILABLE = bool(_TEENAGE_AGI_ENDPOINT)
_TEENAGE_AGI_IMPORT_ERROR = None if _TEENAGE_AGI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Teenage AGI adapter"
)


_logger = logging.getLogger("oktimas.teenage_agi")


def is_teenage_agi_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TEENAGE_AGI_AVAILABLE


def teenage_agi_memory_add(text: str, namespace: str = "teenage_agi") -> str:
    """Store a note in the OKTIMAS memory layer under the Teenage AGI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def teenage_agi_memory_search(query: str, namespace: str = "teenage_agi", k: int = 3) -> list:
    """Search OKTIMAS memory for Teenage AGI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def teenage_agi_get_info() -> dict:
    """Return Teenage AGI integration info for discovery/registry."""
    return {
        "name": "Teenage AGI",
        "repo": "https://github.com/seanpixel/Teenage-AGI",
        "license": "MIT",
        "kind": "adapter",
        "available": _TEENAGE_AGI_AVAILABLE,
        "load_error": _TEENAGE_AGI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_teenage_agi_available",
            "teenage_agi_memory_add",
            "teenage_agi_memory_search",
        ],
    }


__all__ = [
    "is_teenage_agi_available",
    "teenage_agi_memory_add",
    "teenage_agi_memory_search",
    "teenage_agi_get_info",
]

if _TEENAGE_AGI_AVAILABLE:
    _logger.info("Teenage AGI adapter configured")
else:
    _logger.debug("Teenage AGI adapter not configured")
