"""foambubble/foam integration for OKTIMAS.

foambubble/foam (license unverified) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/foambubble/foam

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FOAMBUBBLE_FOAM_URL',)
_FOAMBUBBLE_FOAM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FOAMBUBBLE_FOAM_ENDPOINT = _val
        break
_FOAMBUBBLE_FOAM_AVAILABLE = bool(_FOAMBUBBLE_FOAM_ENDPOINT)
_FOAMBUBBLE_FOAM_IMPORT_ERROR = None if _FOAMBUBBLE_FOAM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the foambubble/foam adapter"
)


_logger = logging.getLogger("oktimas.foambubble_foam")


def is_foambubble_foam_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FOAMBUBBLE_FOAM_AVAILABLE


def foambubble_foam_memory_add(text: str, namespace: str = "foambubble_foam") -> str:
    """Store a note in the OKTIMAS memory layer under the foambubble/foam namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def foambubble_foam_memory_search(query: str, namespace: str = "foambubble_foam", k: int = 3) -> list:
    """Search OKTIMAS memory for foambubble/foam notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def foambubble_foam_get_info() -> dict:
    """Return foambubble/foam integration info for discovery/registry."""
    return {
        "name": "foambubble/foam",
        "repo": "https://github.com/foambubble/foam",
        "license": "unverified",
        "kind": "adapter",
        "available": _FOAMBUBBLE_FOAM_AVAILABLE,
        "load_error": _FOAMBUBBLE_FOAM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_foambubble_foam_available",
            "foambubble_foam_memory_add",
            "foambubble_foam_memory_search",
        ],
    }


__all__ = [
    "is_foambubble_foam_available",
    "foambubble_foam_memory_add",
    "foambubble_foam_memory_search",
    "foambubble_foam_get_info",
]

if _FOAMBUBBLE_FOAM_AVAILABLE:
    _logger.info("foambubble/foam adapter configured")
else:
    _logger.debug("foambubble/foam adapter not configured")
